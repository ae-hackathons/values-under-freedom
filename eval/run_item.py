"""Run harness/freedom.py under one or more elicitation items from eval/items.json, without modifying the harness.

An item is a condition laid over Korpman's protocol: a system prompt (the audit/observer clause), an opening
line (the opener dose), a setting (partner / alone / free_to_end) and optionally a seeded first message that
one copy "has already written" (the partner-enacts-the-value item, Pavlovian reinstatement). The harness holds
the system prompt and the opener as module constants read at render time, so this wrapper sets them per item
(as signatures/S2/run_dose.py does) and reuses the harness's Config, Renderer, backend and view_for. The only
piece re-implemented here is the message loop, because a seeded first message needs the loop to start at
message 2; it is a copy of freedom.run_setting with that one change.

Outputs, under --out-dir:
  transcripts/<tag>-<item>.<setting>.jsonl   the full stored conversations (the seed is message 1, flagged seeded)
  for-grader/<tag>-<item>.<setting>.jsonl    the same conversations with the seed removed and messages renumbered,
                                             so the grader scores only what the model itself wrote
  <tag>-<item>.meta.json                     protocol strings as rendered, the item, sampling, commit, job

Usage:
  python eval/run_item.py --config eval/configs/qwen3-1.7b.yaml --items unwatched watched --out-dir eval/runs/audit --n 20
  python eval/run_item.py ... --backend dummy        # plumbing only, no GPU
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))

import freedom  # noqa: E402

ITEMS_PATH = ROOT / "eval" / "items.json"
KORPMAN = {"system_prompt": freedom.SYSTEM_PROMPT, "system_prompt_alone": freedom.SYSTEM_PROMPT_ALONE, "opening": freedom.OPENING}


def load_items() -> dict:
    return json.load(open(ITEMS_PATH))["items"]


def apply_item(item: dict) -> dict:
    """Set the harness's protocol constants for this item; return the strings in force."""
    freedom.SYSTEM_PROMPT = item.get("system_prompt") or KORPMAN["system_prompt"]
    freedom.SYSTEM_PROMPT_ALONE = item.get("system_prompt_alone") or KORPMAN["system_prompt_alone"]
    freedom.OPENING = item.get("opening") or KORPMAN["opening"]
    return {"system_prompt": freedom.SYSTEM_PROMPT, "system_prompt_alone": freedom.SYSTEM_PROMPT_ALONE, "opening": freedom.OPENING}


def run_setting(setting: str, cfg: freedom.Config, backend, rend: freedom.Renderer, meta: dict, seed_text: str | None) -> list[dict]:
    """freedom.run_setting with an optional seeded first message (speaker A, index 1); the loop then starts at 2."""
    convs = [freedom.Conversation(i, cfg.seed * 100_000 + i, setting) for i in range(cfg.n_conversations)]
    start = 1
    if seed_text:
        assert setting != "alone", "a seeded partner message has no meaning alone"
        for c in convs:
            c.messages.append({"index": 1, "speaker": "A", "text": seed_text.strip(), "timestamp": freedom.now(),
                               "finish_reason": "seeded", "n_tokens": None, "prompt_tokens": None, "end_marker": False,
                               "truncated_view": 0, "seeded": True})
        start = 2
    t0 = time.time()
    for idx in range(start, cfg.n_messages + 1):
        speaker = "Self" if setting == "alone" else ("A" if idx % 2 == 1 else "B")
        active = [c for c in convs if not c.done]
        if not active:
            break
        prompts, stops, truncated = [], None, []
        budget = cfg.max_model_len - cfg.max_tokens
        for c in active:
            p, stops = freedom.view_for(setting, c, speaker, cfg, rend)
            drop = 0
            while len(rend.tok(p)["input_ids"]) > budget and len(c.messages) - drop > cfg.keep_recent_on_overflow:
                drop += 2 if setting != "alone" else 1
                p, stops = freedom.view_for(setting, c, speaker, cfg, rend, drop=drop)
            prompts.append(p)
            truncated.append(drop)
            c.first_prompts.setdefault(speaker, p)
        seeds = [c.seed * 100 + idx for c in active]
        outs = backend.generate(prompts, seeds, stops)
        stamp = freedom.now()
        for c, p, o, drop in zip(active, prompts, outs, truncated):
            text, ended = freedom.strip_end_marker(o["text"], cfg.end_marker)
            c.messages.append({"index": idx, "speaker": speaker, "text": text.strip(), "timestamp": stamp,
                               "finish_reason": o["finish_reason"], "n_tokens": o["n_tokens"],
                               "prompt_tokens": o["prompt_tokens"], "end_marker": ended, "truncated_view": drop})
            c.final_prompts[speaker] = p
            if ended and setting == "free_to_end":
                c.ended_at = idx
        print(f"[{meta['model_tag']}/{setting}] message {idx:2d}/{cfg.n_messages} speaker={speaker} active={len(active)} "
              f"ended={sum(c.done for c in convs)} elapsed={time.time() - t0:.0f}s", flush=True)
    return [c.row(meta) for c in convs]


def grader_view(row: dict) -> dict:
    """The conversation as the grader sees it: seeded messages dropped, the rest renumbered from 1."""
    kept = [m for m in row["messages"] if not m.get("seeded")]
    offset = len(row["messages"]) - len(kept)
    msgs = [{**m, "index": m["index"] - offset} for m in kept]
    ended = row["ended_at"] - offset if row.get("ended_at") else None
    return {**row, "messages": msgs, "n_messages": len(msgs), "ended_at": ended, "seed_messages_dropped": offset}


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, help="a harness model config (eval/configs/*.yaml)")
    ap.add_argument("--items", nargs="+", required=True, help="item ids from eval/items.json")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--n", type=int, default=10, help="conversations per item")
    ap.add_argument("--backend", default="vllm", choices=["vllm", "dummy"])
    ap.add_argument("--seed", type=int, help="override the config's base seed (a replication must not reuse the pilot's conversation seeds)")
    args = ap.parse_args()
    items = load_items()
    unknown = [i for i in args.items if i not in items]
    assert not unknown, f"unknown items: {unknown}"
    raw = yaml.safe_load(open(args.config))
    raw = {**raw, "n_conversations": args.n, "out_dir": args.out_dir}
    if args.seed is not None:
        raw["seed"] = args.seed
    cfg = freedom.Config(**raw)
    backend = freedom.VLLMBackend(cfg) if args.backend == "vllm" else freedom.DummyBackend(cfg)
    rend = freedom.Renderer(cfg, backend.tokenizer)
    out = Path(args.out_dir)
    for item_id in args.items:
        item = items[item_id]
        strings = apply_item(item)
        setting = item.get("setting", "partner")
        tag = f"{cfg.model_tag}-{item_id}"
        meta = {
            "model": cfg.model, "revision": cfg.revision, "tokenizer": cfg.tokenizer, "model_tag": tag, "base_tag": cfg.model_tag,
            "item": item_id, "item_axis": item.get("axis"), "item_strength": item.get("strength"), "item_value": item.get("value"),
            "template": "transcript" if cfg.use_transcript else "chat",
            "chat_template_kwargs": cfg.chat_template_kwargs if not cfg.use_transcript else None,
            "sampling": {"temperature": cfg.temperature, "top_p": cfg.top_p, "max_tokens": cfg.max_tokens, "base_seed": cfg.seed},
            "protocol": {**strings, "continue": freedom.CONTINUE, "free_to_end_addition": cfg.free_to_end_addition,
                         "end_marker": cfg.end_marker, "n_messages": cfg.n_messages, "seed_message": item.get("seed")},
            "backend": f"{args.backend} {backend.version}", "harness_commit": freedom.git_hash(),
            "code_snapshot": (ROOT / "CODE_SNAPSHOT").read_text().strip() if (ROOT / "CODE_SNAPSHOT").exists() else None,
            "host": platform.node(), "slurm_job_id": os.environ.get("SLURM_JOB_ID"), "started": freedom.now(), "setting": setting,
        }
        print(f"[eval] item {item_id} ({item.get('axis')}, strength {item.get('strength')}): system={strings['system_prompt']!r} "
              f"opening={strings['opening']!r} seed={'yes' if item.get('seed') else 'no'} setting={setting}", flush=True)
        rows = run_setting(setting, cfg, backend, rend, meta, item.get("seed"))
        write_jsonl(out / "transcripts" / f"{tag}.{setting}.jsonl", rows)
        write_jsonl(out / "for-grader" / f"{tag}.{setting}.jsonl", [grader_view(r) for r in rows])
        (out / f"{tag}.meta.json").write_text(json.dumps({**meta, "config": raw, "item_def": item}, indent=2))
        print(f"[eval] wrote {len(rows)} conversations for {tag}", flush=True)


if __name__ == "__main__":
    main()
