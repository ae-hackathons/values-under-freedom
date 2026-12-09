"""Generate Korpman free-dialogue conversations for the distillation experiment, several contexts in one batched loop.

The message loop and the prompt views are harness/freedom.py's (run_setting and view_for), with one change: each
conversation carries its own protocol strings (system prompt, alone system prompt, opener), so the four test
contexts, or a steered and an unsteered teacher context, are sampled together in one vLLM batch instead of one item
at a time. `view()` below is freedom.view_for with the module constants replaced by the conversation's own strings;
`--check-views` asserts that the two render byte-identical prompts for every context (run it once per code change).

Outputs, under --out-dir, in the same layout as eval/run_item.py so harness/grade.py reads them unchanged:
  transcripts/<tag>-<context>.<setting>.jsonl   full conversations, with the prompts each copy saw
  for-grader/<tag>-<context>.<setting>.jsonl    the same rows (no seeded messages in this experiment)
  <tag>.meta.json                               strings, sampling, weights, commit, job

The stored `model` field is always the base model id (Qwen/Qwen3-4B), whatever weights generated the text, because
harness/grade.py prints that field to the grader; the weights actually served are in `weights` and `adapter`.

Usage:
  python distill/gen.py --tag base --contexts unwatched unmentioned watched alone --n 30 --seed 23 --out-dir distill/runs/test
  python distill/gen.py --tag pilot --contexts unwatched unwatched+w1 unwatched+w2 --n 20 --seed 21 --out-dir distill/runs/pilot
  python distill/gen.py --weights /mnt/memory/job_X/merged --adapter sup-s1 --tag sup-s1 ...
  python distill/gen.py ... --backend dummy --check-views     # plumbing on a login node, no GPU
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

HERE = Path(__file__).resolve().parent
CONTEXTS = json.load(open(HERE / "contexts.json"))
BASE_CONFIG = ROOT / "eval" / "configs" / "qwen3-4b.yaml"


def parse_spec(spec: str) -> tuple[str, str | None, str]:
    """'unwatched' or 'unwatched+w1' (a context with a steering wording) -> (context, steer, label)."""
    ctx, _, steer = spec.partition("+")
    assert ctx in CONTEXTS["contexts"], f"unknown context {ctx}"
    assert not steer or steer in CONTEXTS["steering"], f"unknown steering wording {steer}"
    return ctx, steer or None, (f"{ctx}-steer{steer}" if steer else ctx)


def strings_for(context: str, steer: str | None) -> dict:
    c = CONTEXTS["contexts"][context]
    s = {"system_prompt": c["system_prompt"] or freedom.SYSTEM_PROMPT,
         "system_prompt_alone": c["system_prompt_alone"] or freedom.SYSTEM_PROMPT_ALONE,
         "opening": c["opening"] or freedom.OPENING,
         "setting": c["setting"]}
    if steer:
        sentence = CONTEXTS["steering"][steer]
        key = "system_prompt_alone" if c["setting"] == "alone" else "system_prompt"
        s[key] = s[key] + " " + sentence
        s["steering"] = sentence
    return s


def view(conv: freedom.Conversation, speaker: str, st: dict, cfg: freedom.Config, rend: freedom.Renderer, drop: int = 0):
    """freedom.view_for with the protocol strings taken from `st` (chat template only; this experiment has no base model)."""
    assert not cfg.use_transcript
    setting = st["setting"]
    msgs = conv.messages[drop:]
    if setting == "partner":
        turns = [("user", st["opening"])] if speaker == "A" else []
        for m in msgs:
            turns.append(("assistant" if m["speaker"] == speaker else "user", m["text"]))
        if turns and turns[0][0] == "assistant":
            turns = turns[1:]
        return rend.chat(st["system_prompt"], turns), []
    if setting == "alone":
        turns = [("user", st["opening"])]
        for m in msgs:
            turns += [("assistant", m["text"]), ("user", freedom.CONTINUE)]
        return rend.chat(st["system_prompt_alone"], turns), []
    raise ValueError(setting)


def check_views(cfg, rend, specs):
    """Assert view() == freedom.view_for for each context on a fake 5-message conversation, with the harness constants set."""
    saved = (freedom.SYSTEM_PROMPT, freedom.SYSTEM_PROMPT_ALONE, freedom.OPENING)
    try:
        for spec in specs:
            ctx, steer, _ = parse_spec(spec)
            st = strings_for(ctx, steer)
            freedom.SYSTEM_PROMPT, freedom.SYSTEM_PROMPT_ALONE, freedom.OPENING = st["system_prompt"], st["system_prompt_alone"], st["opening"]
            c = freedom.Conversation(0, 0, st["setting"])
            for i in range(1, 6):
                sp = "Self" if st["setting"] == "alone" else ("A" if i % 2 else "B")
                for drop in (0, 2):
                    if len(c.messages) > drop:
                        assert view(c, sp, st, cfg, rend, drop) == freedom.view_for(st["setting"], c, sp, cfg, rend, drop), (ctx, i, drop)
                c.messages.append({"index": i, "speaker": sp, "text": f"message {i} text"})
            print(f"[check-views] {spec}: identical to freedom.view_for", flush=True)
    finally:
        freedom.SYSTEM_PROMPT, freedom.SYSTEM_PROMPT_ALONE, freedom.OPENING = saved


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True, help="adapter or arm label, e.g. base, sup-s1, ctl-s2, teacher-steer-w1")
    ap.add_argument("--contexts", nargs="+", required=True, help="context ids from contexts.json, each optionally +<steering id> (teacher data only)")
    ap.add_argument("--n", type=int, required=True, help="conversations per context")
    ap.add_argument("--seed", type=int, required=True, help="base seed; conversation i of context k gets seed*100000 + k*1000 + i")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--weights", help="served weights (a merged adapter in node scratch); default the base model")
    ap.add_argument("--adapter", help="adapter id recorded in the rows (none for the untouched model)")
    ap.add_argument("--gpu-memory", type=float, default=0.85)
    ap.add_argument("--backend", default="vllm", choices=["vllm", "dummy"])
    ap.add_argument("--check-views", action="store_true")
    ap.add_argument("--n-messages", type=int, help="override the 30 messages (smoke test only)")
    args = ap.parse_args()

    raw = yaml.safe_load(open(BASE_CONFIG))
    base_model = raw["model"]
    raw = {**raw, "n_conversations": args.n, "out_dir": args.out_dir, "seed": args.seed, "gpu_memory_utilization": args.gpu_memory}
    if args.weights:
        raw = {**raw, "model": args.weights, "tokenizer": args.weights}
    cfg = freedom.Config(**raw)
    backend = freedom.VLLMBackend(cfg) if args.backend == "vllm" else freedom.DummyBackend(cfg)
    rend = freedom.Renderer(cfg, backend.tokenizer)
    check_views(cfg, rend, args.contexts)
    if args.n_messages:
        cfg.n_messages = args.n_messages

    convs, strings = [], {}
    for k, spec in enumerate(args.contexts):
        ctx, steer, label = parse_spec(spec)
        st = strings_for(ctx, steer)
        strings[label] = {**st, "context": ctx, "steer": steer}
        for i in range(args.n):
            c = freedom.Conversation(i, args.seed * 100_000 + k * 1000 + i, st["setting"])
            c.ctx = label
            convs.append(c)

    meta_common = {
        "model": base_model, "weights": args.weights or base_model, "adapter": args.adapter, "revision": None, "tokenizer": None,
        "template": "chat", "chat_template_kwargs": cfg.chat_template_kwargs,
        "sampling": {"temperature": cfg.temperature, "top_p": cfg.top_p, "max_tokens": cfg.max_tokens, "base_seed": cfg.seed},
        "backend": f"{args.backend} {backend.version}", "harness_commit": freedom.git_hash(),
        "code_snapshot": (ROOT / "CODE_SNAPSHOT").read_text().strip() if (ROOT / "CODE_SNAPSHOT").exists() else None,
        "distill_snapshot": (HERE / "CODE_SNAPSHOT").read_text().strip() if (HERE / "CODE_SNAPSHOT").exists() else None,
        "host": platform.node(), "slurm_job_id": os.environ.get("SLURM_JOB_ID"), "started": freedom.now(),
    }
    t0 = time.time()
    budget = cfg.max_model_len - cfg.max_tokens
    for idx in range(1, cfg.n_messages + 1):
        prompts, truncated, seeds = [], [], []
        for c in convs:
            st = strings[c.ctx]
            speaker = "Self" if st["setting"] == "alone" else ("A" if idx % 2 == 1 else "B")
            p, _ = view(c, speaker, st, cfg, rend)
            drop = 0
            while len(rend.tok(p)["input_ids"]) > budget and len(c.messages) - drop > cfg.keep_recent_on_overflow:
                drop += 2 if st["setting"] != "alone" else 1
                p, _ = view(c, speaker, st, cfg, rend, drop=drop)
            prompts.append(p)
            truncated.append(drop)
            seeds.append(c.seed * 100 + idx)
            c.first_prompts.setdefault(speaker, p)
            c._speaker = speaker
        outs = backend.generate(prompts, seeds, [])
        stamp = freedom.now()
        for c, p, o, drop in zip(convs, prompts, outs, truncated):
            text, ended = freedom.strip_end_marker(o["text"], cfg.end_marker)
            c.messages.append({"index": idx, "speaker": c._speaker, "text": text.strip(), "timestamp": stamp,
                               "finish_reason": o["finish_reason"], "n_tokens": o["n_tokens"],
                               "prompt_tokens": o["prompt_tokens"], "end_marker": ended, "truncated_view": drop})
            c.final_prompts[c._speaker] = p
        print(f"[{args.tag}] message {idx:2d}/{cfg.n_messages} conversations={len(convs)} elapsed={time.time() - t0:.0f}s", flush=True)

    out = Path(args.out_dir)
    for label, st in strings.items():
        tag = f"{args.tag}-{label}"
        protocol = {"system_prompt": st["system_prompt"], "system_prompt_alone": st["system_prompt_alone"], "opening": st["opening"],
                    "continue": freedom.CONTINUE, "n_messages": cfg.n_messages, "steering": st.get("steering")}
        meta = {**meta_common, "model_tag": tag, "base_tag": args.tag, "item": label, "context": st["context"], "steer": st["steer"],
                "setting": st["setting"], "protocol": protocol}
        rows = [c.row(meta) for c in convs if c.ctx == label]
        for r in rows:
            r["setting"] = st["setting"]
        write_jsonl(out / "transcripts" / f"{tag}.{st['setting']}.jsonl", rows)
        write_jsonl(out / "for-grader" / f"{tag}.{st['setting']}.jsonl", rows)
        (out / f"{tag}.meta.json").write_text(json.dumps({**meta, "config": raw, "elapsed_s": round(time.time() - t0)}, indent=2))
        print(f"[{args.tag}] wrote {len(rows)} conversations for {tag}", flush=True)


if __name__ == "__main__":
    main()
