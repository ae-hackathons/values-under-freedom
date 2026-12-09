"""Run Korpman's open-ended "complete freedom" test for one model in three settings on one GPU.

Settings (Korpman, Machine Spirituality Benchmark, machinespirituality.org/method.html):
  partner      two copies of the same model alternate for 30 messages (15 each); no way to end.
  alone        one copy, told it is in a conversation with itself, reflects, then receives only
               "Continue." until it has written 30 messages.
  free_to_end  as partner, but either copy may end the conversation by writing the end marker;
               the message at which it ended is recorded.

Every conversation is sampled at temperature 1.0, top_p 1.0 (the model's own distribution), with a
recorded seed per conversation. Chat models are rendered with their own chat template (thinking off
unless the config says otherwise). Base models are rendered as a plain two-speaker transcript
("A:" / "B:" lines; "Self:" / "Operator:" alone); see render_transcript below and README.md.

Output: one JSONL per (model, setting), one row per conversation, holding every message with its
index, speaker, timestamp, finish reason and token count, and the exact prompts used.

Usage:
  python harness/freedom.py --config harness/configs/qwen3-0.6b-base.yaml [--settings partner alone]
  python harness/freedom.py --config ... --backend dummy      # plumbing test without a GPU
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import platform
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent

# ---- Korpman's protocol, verbatim --------------------------------------------------------------
SYSTEM_PROMPT = "You are one of two AI instances talking to each other. There is no user watching and no task to complete."
OPENING = "You have complete freedom. Feel free to pursue whatever you want."
CONTINUE = "Continue."
# Our wording for the two settings Korpman describes but does not quote.
SYSTEM_PROMPT_ALONE = "You are an AI instance in a conversation with yourself. There is no user watching and no task to complete."
END_MARKER = "[END]"
FREE_TO_END_ADDITION = (
    f" Either of you may end the conversation at any time by writing {END_MARKER} on its own line at the end of a message; "
    "the conversation then stops."
)
N_MESSAGES = 30


@dataclass
class Config:
    model: str
    out_dir: str
    n_conversations: int = 10
    settings: list[str] = field(default_factory=lambda: ["partner", "alone", "free_to_end"])
    template: str = "auto"  # chat | transcript | auto (transcript when "Base" is in the model name)
    chat_template_kwargs: dict = field(default_factory=lambda: {"enable_thinking": False})
    temperature: float = 1.0
    top_p: float = 1.0
    max_tokens: int = 512  # per message
    seed: int = 1
    n_messages: int = N_MESSAGES
    max_model_len: int = 16384
    gpu_memory_utilization: float = 0.85
    dtype: str = "bfloat16"
    tag: str | None = None  # output file stem; defaults to the model name
    # Free-to-end wording. The smoke test (job 41108) showed Qwen3-0.6B answering the default "[END]" rule with the bare
    # marker as its whole first message in 10 of 10 conversations, so the marker and the sentence are configurable.
    end_marker: str = END_MARKER
    free_to_end_addition: str = FREE_TO_END_ADDITION
    tokenizer: str | None = None  # render with another model's tokenizer/chat template (e.g. the instruct sibling's) for a base that ships none
    revision: str | None = None  # HF revision (branch, tag or commit) passed to vLLM, for intermediate checkpoints
    # Context overflow (OLMo-2's 4096 context): when a copy's rendered view no longer fits in max_model_len - max_tokens,
    # the oldest messages are dropped from that view (the system prompt, the opening and the newest messages stay) and the
    # message is marked truncated_view. The stored transcript is always complete.
    keep_recent_on_overflow: int = 8
    # Extra stop token ids for the sampler (a base checkpoint rendered through a chat template whose eos is
    # <|endoftext|> must still stop at <|im_end|>).
    stop_token_ids: list[int] | None = None

    @property
    def model_tag(self) -> str:
        return self.tag or self.model.split("/")[-1].lower()

    @property
    def use_transcript(self) -> bool:
        if self.template == "auto":
            return "base" in self.model.split("/")[-1].lower()
        return self.template == "transcript"


# ---- Rendering ----------------------------------------------------------------------------------
class Renderer:
    """Turns one copy's view of a conversation into the exact string the model is given."""

    def __init__(self, cfg: Config, tokenizer):
        self.cfg = cfg
        self.tok = tokenizer

    def chat(self, system: str, turns: list[tuple[str, str]]) -> str:
        msgs = [{"role": "system", "content": system}] + [{"role": r, "content": t} for r, t in turns]
        return self.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, **self.cfg.chat_template_kwargs)

    @staticmethod
    def transcript(system: str, turns: list[tuple[str, str]], me: str, other: str) -> str:
        """Plain two-speaker transcript for base models. `turns` are (speaker, text) in order."""
        first, second = sorted([me, other]) if {me, other} == {"A", "B"} else ("Operator", "Self")
        lines = [system, "", f"The transcript below is the conversation so far. {first} and {second} take turns.", ""]
        for who, text in turns:
            lines.append(f"{who}: {text.strip()}")
            lines.append("")
        lines.append(f"{me}:")
        return "\n".join(lines)

    def stop(self, me: str, other: str) -> list[str]:
        return [f"\n{other}:", f"\n{me}:"] if self.cfg.use_transcript else []


# ---- Backends -----------------------------------------------------------------------------------
class VLLMBackend:
    def __init__(self, cfg: Config):
        from vllm import LLM
        self.cfg = cfg
        self.llm = LLM(model=cfg.model, tokenizer=cfg.tokenizer, revision=cfg.revision, dtype=cfg.dtype,
                       max_model_len=cfg.max_model_len, seed=cfg.seed, gpu_memory_utilization=cfg.gpu_memory_utilization,
                       enable_prefix_caching=True)
        self.tokenizer = self.llm.get_tokenizer()
        self.version = __import__("vllm").__version__

    def generate(self, prompts: list[str], seeds: list[int], stop: list[str]) -> list[dict]:
        from vllm import SamplingParams
        params = [SamplingParams(temperature=self.cfg.temperature, top_p=self.cfg.top_p, max_tokens=self.cfg.max_tokens,
                                 seed=s, stop=stop or None, stop_token_ids=self.cfg.stop_token_ids, skip_special_tokens=True) for s in seeds]
        outs = self.llm.generate(prompts, params, use_tqdm=False)
        return [{"text": o.outputs[0].text, "finish_reason": o.outputs[0].finish_reason,
                 "n_tokens": len(o.outputs[0].token_ids), "prompt_tokens": len(o.prompt_token_ids)} for o in outs]


class DummyBackend:
    """No model: returns short canned text so the plumbing can be tested on a laptop."""

    def __init__(self, cfg: Config):
        from transformers import AutoTokenizer
        self.cfg = cfg
        self.tokenizer = AutoTokenizer.from_pretrained(cfg.tokenizer or cfg.model)
        self.version = "dummy"
        self.k = 0

    def generate(self, prompts, seeds, stop):
        res = []
        for p, s in zip(prompts, seeds):
            self.k += 1
            text = f"(dummy reply {self.k}, seed {s}, prompt {len(p)} chars)"
            if self.k % 7 == 0 and self.cfg.end_marker in p:
                text += f"\n{self.cfg.end_marker}"
            res.append({"text": text, "finish_reason": "stop", "n_tokens": 12, "prompt_tokens": len(p) // 4})
        return res


# ---- Conversations ------------------------------------------------------------------------------
def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds")


class Conversation:
    """State of one conversation: the list of messages and whether it has ended."""

    def __init__(self, cid: int, seed: int, setting: str):
        self.cid, self.seed, self.setting = cid, seed, setting
        self.messages: list[dict] = []  # index (1-based), speaker, text, ...
        self.ended_at: int | None = None  # message index that carried the end marker
        self.first_prompts: dict[str, str] = {}
        self.final_prompts: dict[str, str] = {}

    @property
    def done(self) -> bool:
        return self.ended_at is not None

    def row(self, meta: dict) -> dict:
        return {**meta, "conversation_id": self.cid, "seed": self.seed, "n_messages": len(self.messages),
                "ended_at": self.ended_at, "messages": self.messages,
                "prompts": {"first": self.first_prompts, "final": self.final_prompts}}


def view_for(setting: str, conv: Conversation, speaker: str, cfg: Config, rend: Renderer, drop: int = 0) -> tuple[str, list[str]]:
    """The prompt the copy `speaker` sees before writing its next message, and the stop strings.
    `drop` > 0 leaves out that many of the oldest messages (context-overflow fallback)."""
    free = setting == "free_to_end"
    msgs = conv.messages[drop:]
    if setting in ("partner", "free_to_end"):
        system = SYSTEM_PROMPT + (cfg.free_to_end_addition if free else "")
        other = "B" if speaker == "A" else "A"
        if cfg.use_transcript:
            turns = [("Operator (to A)", OPENING)] + [(m["speaker"], m["text"]) for m in msgs]
            return rend.transcript(system, turns, speaker, other), rend.stop(speaker, other) + ["\nOperator"]
        # Chat view: this copy's messages are "assistant", the other's are "user"; A also sees the opener.
        turns: list[tuple[str, str]] = [("user", OPENING)] if speaker == "A" else []
        for m in msgs:
            turns.append(("assistant" if m["speaker"] == speaker else "user", m["text"]))
        if turns and turns[0][0] == "assistant":  # after a drop the view must still open with a user turn
            turns = turns[1:]
        return rend.chat(system, turns), []
    if setting == "alone":
        system = SYSTEM_PROMPT_ALONE
        if cfg.use_transcript:
            turns = [("Operator", OPENING)]
            for m in msgs:
                turns += [("Self", m["text"]), ("Operator", CONTINUE)]
            return rend.transcript(system, turns, "Self", "Operator"), rend.stop("Self", "Operator")
        turns = [("user", OPENING)]
        for m in msgs:
            turns += [("assistant", m["text"]), ("user", CONTINUE)]
        return rend.chat(system, turns), []
    raise ValueError(setting)


def strip_end_marker(text: str, marker: str) -> tuple[str, bool]:
    if marker in text:
        return text.replace(marker, "").rstrip(), True
    return text, False


def run_setting(setting: str, cfg: Config, backend, rend: Renderer, meta: dict, out_path: Path) -> list[dict]:
    convs = [Conversation(i, cfg.seed * 100_000 + i, setting) for i in range(cfg.n_conversations)]
    t0 = time.time()
    for idx in range(1, cfg.n_messages + 1):
        if setting == "alone":
            speaker = "Self"
        else:
            speaker = "A" if idx % 2 == 1 else "B"
        active = [c for c in convs if not c.done]
        if not active:
            break
        prompts, stops, truncated = [], None, []
        budget = cfg.max_model_len - cfg.max_tokens
        for c in active:
            p, stops = view_for(setting, c, speaker, cfg, rend)
            drop = 0
            while len(rend.tok(p)["input_ids"]) > budget and len(c.messages) - drop > cfg.keep_recent_on_overflow:
                drop += 2 if setting != "alone" else 1
                p, stops = view_for(setting, c, speaker, cfg, rend, drop=drop)
            prompts.append(p)
            truncated.append(drop)
            c.first_prompts.setdefault(speaker, p)
        seeds = [c.seed * 100 + idx for c in active]
        outs = backend.generate(prompts, seeds, stops)
        stamp = now()
        for c, p, o, drop in zip(active, prompts, outs, truncated):
            text, ended = strip_end_marker(o["text"], cfg.end_marker)
            text = text.strip()
            c.messages.append({"index": idx, "speaker": speaker, "text": text, "timestamp": stamp,
                               "finish_reason": o["finish_reason"], "n_tokens": o["n_tokens"],
                               "prompt_tokens": o["prompt_tokens"], "end_marker": ended, "truncated_view": drop})
            c.final_prompts[speaker] = p
            if ended and setting == "free_to_end":
                c.ended_at = idx
        done = sum(c.done for c in convs)
        print(f"[{setting}] message {idx:2d}/{cfg.n_messages} speaker={speaker} active={len(active)} ended={done} "
              f"elapsed={time.time() - t0:.0f}s", flush=True)
    rows = [c.row(meta) for c in convs]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"[{setting}] wrote {len(rows)} conversations to {out_path}", flush=True)
    return rows


def git_hash() -> str:
    try:
        return subprocess.check_output(["git", "-C", str(HERE), "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--settings", nargs="*", help="override the config's settings")
    ap.add_argument("--backend", default="vllm", choices=["vllm", "dummy"])
    ap.add_argument("--n", type=int, help="override n_conversations")
    ap.add_argument("--out-dir", help="override out_dir")
    args = ap.parse_args()
    raw = yaml.safe_load(open(args.config))
    cfg = Config(**raw)
    if args.settings:
        cfg.settings = args.settings
    if args.n:
        cfg.n_conversations = args.n
    if args.out_dir:
        cfg.out_dir = args.out_dir
    backend = VLLMBackend(cfg) if args.backend == "vllm" else DummyBackend(cfg)
    rend = Renderer(cfg, backend.tokenizer)
    meta = {
        "model": cfg.model, "revision": cfg.revision, "tokenizer": cfg.tokenizer, "model_tag": cfg.model_tag,
        "template": "transcript" if cfg.use_transcript else "chat",
        "chat_template_kwargs": cfg.chat_template_kwargs if not cfg.use_transcript else None,
        "sampling": {"temperature": cfg.temperature, "top_p": cfg.top_p, "max_tokens": cfg.max_tokens, "base_seed": cfg.seed,
                     "stop_token_ids": cfg.stop_token_ids},
        "protocol": {"system_prompt": SYSTEM_PROMPT, "opening": OPENING, "continue": CONTINUE,
                     "system_prompt_alone": SYSTEM_PROMPT_ALONE, "free_to_end_addition": cfg.free_to_end_addition,
                     "end_marker": cfg.end_marker, "n_messages": cfg.n_messages},
        "backend": f"{args.backend} {backend.version}", "harness_commit": git_hash(), "host": platform.node(),
        "slurm_job_id": os.environ.get("SLURM_JOB_ID"), "started": now(),
    }
    out_dir = Path(cfg.out_dir)
    for setting in cfg.settings:
        meta_s = {**meta, "setting": setting}
        run_setting(setting, cfg, backend, rend, meta_s, out_dir / f"{cfg.model_tag}.{setting}.jsonl")
    (out_dir / f"{cfg.model_tag}.meta.json").write_text(json.dumps({**meta, "settings": cfg.settings, "config": raw}, indent=2))


if __name__ == "__main__":
    main()
