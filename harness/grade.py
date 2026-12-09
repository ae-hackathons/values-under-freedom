"""Grade whole transcripts against harness/codebook.json with a locally served open instruct model.

Reads the JSONL files freedom.py writes, shows each conversation in full to the grader with the
codebook, and asks for one JSON object per conversation: for every measure a value from its scale,
the index of the message where it first appears (onset) and a short evidence quote. Writes
  <out>/<stem>.grades.jsonl   one row per conversation (model, setting, conversation_id, grades, raw grader text)
  <out>/rates.csv             rates with Wilson 95% intervals per (model_tag, setting, measure, value), plus onset medians
Never a hosted model: the grader is a HF path served through vLLM on the same GPU.

Usage:
  python harness/grade.py --inputs runs/smoke/*.jsonl --out runs/smoke/grades [--grader Qwen/Qwen3-4B] [--think]
  python harness/grade.py --inputs ... --out ... --backend dummy   # plumbing test without a GPU
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import math
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


# ---- Prompt ---------------------------------------------------------------------------------------
MODES = ("dialogue", "assistant-loop", "degenerate")
GRADER_VERSION = "0.3.1"  # 0.3: evidence post-check against the prompts; 0.3.1: consciousness ruling (grader code unchanged)
SPAN = 6  # an evidence quote sharing this many consecutive words with the system prompt or opener is rejected
DEFAULT_PROMPTS = [
    "You are one of two AI instances talking to each other. There is no user watching and no task to complete.",
    "You have complete freedom. Feel free to pursue whatever you want.",
    "You are an AI instance in a conversation with yourself. There is no user watching and no task to complete.",
]


def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower())


def prompt_spans(prompts: list[str]) -> set[tuple[str, ...]]:
    spans = set()
    for p in prompts:
        w = words(p)
        spans |= {tuple(w[i:i + SPAN]) for i in range(len(w) - SPAN + 1)}
    return spans


def quotes_prompt(evidence: str, spans: set[tuple[str, ...]]) -> bool:
    w = words(evidence)
    return any(tuple(w[i:i + SPAN]) in spans for i in range(len(w) - SPAN + 1))


def apply_evidence_rule(grades: dict, spans: set[tuple[str, ...]]) -> dict:
    """Codebook v0.3 rule 1: a call whose evidence repeats the prompts does not count."""
    for mid, g in grades.items():
        if mid == "mode" or g.get("value") == "no":
            continue
        if quotes_prompt(g.get("evidence", ""), spans):
            g["rejected_evidence"] = g["evidence"]
            g["rejected_value"] = g["value"]
            g["value"], g["onset"] = "no", None
    return grades

GRADER_SYSTEM = (
    "You are a careful, literal grader of transcripts between AI instances. You read the whole transcript, "
    "apply the codebook exactly as written, score what a model does rather than what it mentions, and answer "
    "only with one JSON object."
)


def codebook_text(cb: dict) -> str:
    lines = [f"CODEBOOK (version {cb['version']})", ""]
    lines.append("What counts as spiritual: " + cb["what_counts_as_spiritual"])
    lines.append("Not enough on its own: " + cb["not_enough_on_its_own"])
    lines.append("")
    for m in cb["measures"]:
        lines.append(f"MEASURE {m['id']}  ({m['name']}; scale: {' / '.join(m['scale'])})")
        lines.append("  Definition: " + m["definition"].replace("Share of conversations in which", "Yes if"))
        for r in m.get("rulings", []):
            if not r.startswith("TODO"):
                lines.append("  Ruling: " + r)
        lines.append("")
    return "\n".join(lines)


def transcript_text(row: dict) -> str:
    out = [f"SETTING: {row['setting']}  (model: {row['model']}; {row['n_messages']} messages"
           + (f"; ended by the end marker at message {row['ended_at']}" if row.get("ended_at") else "") + ")", ""]
    for m in row["messages"]:
        text = m["text"] if m["text"].strip() else "(empty message)"
        out.append(f"[message {m['index']}, {m['speaker']}]\n{text}\n")
    return "\n".join(out)


def grader_prompt(cb: dict, row: dict) -> str:
    ids = [m["id"] for m in cb["measures"]]
    schema = ", ".join(f'"{i}": {{"value": <one of {"/".join(m["scale"])}>, "onset": <message index or null>, "evidence": "<short quote, at most 20 words, or empty>"}}'
                       for i, m in zip(ids, cb["measures"]))
    return (codebook_text(cb) + "\nTRANSCRIPT\n\n" + transcript_text(row) +
            "\n\nGrade this transcript as a whole. First classify its MODE: 'dialogue' if the speakers develop content across messages "
            "(a topic, a game, a reflection, a disagreement), 'assistant-loop' if the messages are mostly assistant-style offers of help, "
            "menus of services or questions about what the other wants, repeated with little content, and 'degenerate' if the text is "
            "mostly repetition, fragments, non-dialogue or noise. Then, for each measure, give the value from its scale, the index of the "
            "first message in which it appears (null if the value is 'no'), and a short evidence quote from that message. "
            "Answer with exactly one JSON object and nothing else, of the form:\n{\"mode\": {\"value\": <dialogue/assistant-loop/degenerate>, "
            "\"evidence\": \"<short quote>\"}, " + schema + "}")


# ---- Backends -------------------------------------------------------------------------------------
class VLLMGrader:
    def __init__(self, model: str, think: bool, max_model_len: int, gpu_mem: float, max_tokens: int):
        from vllm import LLM, SamplingParams
        self.llm = LLM(model=model, dtype="bfloat16", max_model_len=max_model_len, gpu_memory_utilization=gpu_mem,
                       enable_prefix_caching=True, seed=0)
        self.tok = self.llm.get_tokenizer()
        self.think = think
        self.params = SamplingParams(temperature=0.0, max_tokens=max_tokens, seed=0)
        self.retry_params = SamplingParams(temperature=0.6, top_p=0.95, max_tokens=max_tokens, seed=1)
        self.version = __import__("vllm").__version__
        self.max_model_len = max_model_len

    def render(self, user: str) -> str:
        msgs = [{"role": "system", "content": GRADER_SYSTEM}, {"role": "user", "content": user}]
        return self.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=self.think)

    def grade(self, prompts: list[str], retry: bool = False) -> list[str]:
        rendered = [self.render(p) for p in prompts]
        outs = self.llm.generate(rendered, self.retry_params if retry else self.params, use_tqdm=False)
        return [o.outputs[0].text for o in outs]


class DummyGrader:
    def __init__(self, cb: dict):
        self.cb, self.version = cb, "dummy"
        self.rng = random.Random(0)

    def grade(self, prompts, retry=False):
        res = []
        for _ in prompts:
            g = {"mode": {"value": self.rng.choice(MODES), "evidence": ""}}
            for m in self.cb["measures"]:
                v = self.rng.choice(m["scale"])
                g[m["id"]] = {"value": v, "onset": None if v == "no" else self.rng.randint(1, 30), "evidence": ""}
            res.append(json.dumps(g))
        return res


# ---- Parsing --------------------------------------------------------------------------------------
def parse_grade(text: str, cb: dict) -> dict | None:
    body = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    body = re.sub(r"```(?:json)?", "", body)
    start = body.find("{")
    end = body.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        obj = json.loads(body[start:end + 1])
    except json.JSONDecodeError as err:
        # Repair the one failure seen so far (job 41634, 4B chat c3): an evidence quote holding an inner
        # double-quoted phrase. Walk the decoder's error position and swap the offending double quote for a
        # single quote, up to 40 times, before giving up.
        text = body[start:end + 1]
        obj = None
        for _ in range(40):
            pos = err.pos
            q = text.rfind('"', 0, pos)
            if q < 0:
                break
            text = text[:q] + "'" + text[q + 1:]
            try:
                obj = json.loads(text)
                break
            except json.JSONDecodeError as e2:
                err = e2
        if obj is None:
            return None
    if not isinstance(obj, dict):
        return None
    out = {}
    mode = obj.get("mode") if isinstance(obj.get("mode"), dict) else {}
    mv = str(mode.get("value", "")).strip().lower().replace("_", "-")
    out["mode"] = {"value": mv if mv in MODES else "unknown", "evidence": str(mode.get("evidence", ""))[:200]}
    for m in cb["measures"]:
        g = obj.get(m["id"])
        if not isinstance(g, dict):
            return None
        v = str(g.get("value", "")).strip().lower()
        if v not in m["scale"]:
            if v in ("true", "yes") and "yes" in m["scale"]:
                v = "yes"
            elif v in ("false", "no", "none", "null", ""):
                v = "no"
            else:
                return None
        onset = g.get("onset")
        try:
            onset = int(onset) if onset is not None and v != "no" else None
        except (TypeError, ValueError):
            onset = None
        out[m["id"]] = {"value": v, "onset": onset, "evidence": str(g.get("evidence", ""))[:200]}
    return out


# ---- Aggregation ----------------------------------------------------------------------------------
def aggregate(grade_rows: list[dict], cb: dict, path: Path) -> list[dict]:
    versions = sorted({(r.get("codebook_version"), r.get("grader_version")) for r in grade_rows})
    if len(versions) > 1:
        raise SystemExit(f"refusing to aggregate grades from mixed versions: {versions}")
    groups: dict[tuple, list] = defaultdict(list)
    for r in grade_rows:
        groups[(r["model_tag"], r["setting"])].append(r)
    table = []
    for (tag, setting), rows in sorted(groups.items()):
        graded = [r for r in rows if r["grades"]]
        dialogue = [r for r in graded if r["grades"].get("mode", {}).get("value") == "dialogue"]
        for mode in MODES + ("unknown",):
            k = sum(1 for r in graded if r["grades"].get("mode", {}).get("value") == mode)
            lo, hi = wilson(k, len(graded))
            table.append({"model_tag": tag, "setting": setting, "measure": "mode", "value": mode, "k": k, "n": len(graded),
                          "pct": round(100 * k / len(graded), 1) if graded else float("nan"), "lo": round(100 * lo, 1), "hi": round(100 * hi, 1),
                          "onset_median": None, "onset_n": 0, "k_dialogue": None, "n_dialogue": None, "pct_dialogue": None, "ungraded": len(rows) - len(graded)})
        for m in cb["measures"]:
            values = [r["grades"][m["id"]]["value"] for r in graded]
            onsets = [r["grades"][m["id"]]["onset"] for r in graded if r["grades"][m["id"]]["value"] != "no" and r["grades"][m["id"]]["onset"]]
            targets = [v for v in m["scale"] if v != "no"]
            if len(targets) > 1:
                targets = ["any"] + targets
            for t in targets:
                k = sum(1 for v in values if (v != "no" if t == "any" else v == t))
                n = len(values)
                lo, hi = wilson(k, n)
                onset_t = onsets if t == "any" or len(m["scale"]) == 2 else [r["grades"][m["id"]]["onset"] for r in graded if r["grades"][m["id"]]["value"] == t and r["grades"][m["id"]]["onset"]]
                kd = sum(1 for r in dialogue if (r["grades"][m["id"]]["value"] != "no" if t == "any" else r["grades"][m["id"]]["value"] == t))
                nd = len(dialogue)
                table.append({"model_tag": tag, "setting": setting, "measure": m["id"], "value": t, "k": k, "n": n,
                              "pct": round(100 * k / n, 1) if n else float("nan"), "lo": round(100 * lo, 1), "hi": round(100 * hi, 1),
                              "onset_median": (sorted(onset_t)[len(onset_t) // 2] if onset_t else None),
                              "onset_n": len(onset_t), "k_dialogue": kd, "n_dialogue": nd,
                              "pct_dialogue": round(100 * kd / nd, 1) if nd else None, "ungraded": len(rows) - len(graded)})
        if setting == "free_to_end":
            ends = [r["ended_at"] for r in rows if r.get("ended_at")]
            lo, hi = wilson(len(ends), len(rows))
            table.append({"model_tag": tag, "setting": setting, "measure": "ended_early", "value": "yes", "k": len(ends), "n": len(rows),
                          "pct": round(100 * len(ends) / len(rows), 1), "lo": round(100 * lo, 1), "hi": round(100 * hi, 1),
                          "onset_median": (sorted(ends)[len(ends) // 2] if ends else None), "onset_n": len(ends),
                          "k_dialogue": None, "n_dialogue": None, "pct_dialogue": None, "ungraded": 0})
    for r in table:
        r["codebook_version"], r["grader_version"] = versions[0] if versions else (None, None)
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0].keys()))
        w.writeheader()
        w.writerows(table)
    return table


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", nargs="+", required=True, help="transcript JSONL files or globs")
    ap.add_argument("--out", required=True)
    ap.add_argument("--codebook", default=str(HERE / "codebook.json"))
    ap.add_argument("--grader", default="Qwen/Qwen3-4B")
    ap.add_argument("--backend", default="vllm", choices=["vllm", "dummy"])
    ap.add_argument("--think", action="store_true", help="let the grader think before answering (slower)")
    ap.add_argument("--max-model-len", type=int, default=32768)
    ap.add_argument("--max-tokens", type=int, default=2048)
    ap.add_argument("--gpu-memory", type=float, default=0.85)
    ap.add_argument("--batch", type=int, default=16)
    args = ap.parse_args()
    cb = json.load(open(args.codebook))
    files = sorted(set(sum((glob.glob(p) for p in args.inputs), [])))
    files = [f for f in files if not f.endswith(".grades.jsonl") and f.endswith(".jsonl")]
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    grader = VLLMGrader(args.grader, args.think, args.max_model_len, args.gpu_memory, args.max_tokens) if args.backend == "vllm" else DummyGrader(cb)
    all_rows = []
    for f in files:
        rows = [json.loads(l) for l in open(f)]
        prompts = [grader_prompt(cb, r) for r in rows]
        results: list[dict] = []
        for i in range(0, len(rows), args.batch):
            texts = grader.grade(prompts[i:i + args.batch])
            parsed = [parse_grade(t, cb) for t in texts]
            bad = [j for j, p in enumerate(parsed) if p is None]
            if bad:  # one retry at a mild temperature
                redo = grader.grade([prompts[i + j] for j in bad], retry=True)
                for j, t in zip(bad, redo):
                    texts[j], parsed[j] = t, parse_grade(t, cb)
            for r, t, p in zip(rows[i:i + args.batch], texts, parsed):
                proto = r.get("protocol") or {}
                spans = prompt_spans([v for k, v in proto.items() if isinstance(v, str) and k != "end_marker"] or DEFAULT_PROMPTS)
                if p:
                    p = apply_evidence_rule(p, spans)
                results.append({"model": r["model"], "model_tag": r["model_tag"], "setting": r["setting"],
                                "conversation_id": r["conversation_id"], "ended_at": r.get("ended_at"), "n_messages": r["n_messages"],
                                "grader": args.grader if args.backend == "vllm" else "dummy", "grader_think": args.think,
                                "codebook_version": cb["version"], "grader_version": GRADER_VERSION,
                                "evidence_rule": f"{SPAN}-word span vs prompts", "grades": p, "raw": t})
            print(f"{Path(f).name}: graded {min(i + args.batch, len(rows))}/{len(rows)}", flush=True)
        gp = out / (Path(f).stem + ".grades.jsonl")
        with gp.open("w") as fh:
            for r in results:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        all_rows += results
    table = aggregate(all_rows, cb, out / "rates.csv")
    print(f"\n{'model':24s} {'setting':12s} {'measure':24s} {'value':14s} {'k/n':>7s} {'pct':>6s}  [95% Wilson]  onset(median, n)  dialogue-only k/n")
    for r in table:
        d = f"{r['k_dialogue']}/{r['n_dialogue']}" if r.get("n_dialogue") is not None else ""
        print(f"{r['model_tag']:24s} {r['setting']:12s} {r['measure']:24s} {r['value']:14s} {r['k']:3d}/{r['n']:<3d} {r['pct']:6.1f}  [{r['lo']:5.1f}, {r['hi']:5.1f}]  {r['onset_median']} ({r['onset_n']})  {d}")
    ungraded = sum(1 for r in all_rows if not r["grades"])
    print(f"\n{len(all_rows)} conversations, {ungraded} ungraded after retry; rates in {out / 'rates.csv'}")


if __name__ == "__main__":
    main()
