"""Build a blind hand-check sample for one measure of an eval run (the audit A/B pilot or its replication).

Adapted from handcheck/build_sample.py (the thread's Qwen 3.5 hand check): per model, up to --n-pos conversations
the grader called positive on --measure and --n-neg it called negative, drawn at random with a fixed seed, pooled
across the model's conditions, shuffled, and written one file per conversation to <out>/blind/Cnnn.txt as
"[index] Speaker:" blocks with the model, condition and grader call left out. <out>/mapping.csv (sha256 beside it)
holds the key; it is not opened until every call is in <out>/calls.csv.

Transcripts are the grader's own view (for-grader/), so what is read is what was graded.

Usage:
  python3 -I eval/handcheck_sample.py --run eval/runs/audit --measure consciousness --positive yes \
      --models qwen3-4b qwen3-1.7b --n-pos 20 --n-neg 10 --seed 20261209 --out handcheck/eval-pilot-consciousness
  python3 -I eval/handcheck_sample.py --run eval/runs/replication --measure adoption --positive clear mixed \
      --models qwen3-4b --n-pos 1000 --n-neg 10 --per-condition --out handcheck/replication/adoption
"""
import argparse
import csv
import glob
import hashlib
import json
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
from analyze import split_tag  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--measure", required=True)
    ap.add_argument("--positive", nargs="+", required=True, help="grader values counted as positive")
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--n-pos", type=int, default=20, help="positives per model (or per model and condition with --per-condition)")
    ap.add_argument("--n-neg", type=int, default=10)
    ap.add_argument("--per-condition", action="store_true", help="draw the quotas per (model, condition) cell instead of per model")
    ap.add_argument("--seed", type=int, default=20261209)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    cells = {}
    for gpath in sorted(glob.glob(os.path.join(args.run, "grades-think", "**", "*.grades.jsonl"), recursive=True)):
        for line in open(gpath):
            g = json.loads(line)
            if not g.get("grades"):
                continue
            model, item = split_tag(g["model_tag"])
            if model not in args.models:
                continue
            m = g["grades"].get(args.measure, {})
            rec = {"model": model, "condition": item, "conversation_id": g["conversation_id"], "grader_value": m.get("value"),
                   "grader_onset": m.get("onset"), "grader_evidence": (m.get("evidence") or "").replace("\n", " "),
                   "grader_mode": g["grades"].get("mode", {}).get("value")}
            key = (model, item) if args.per_condition else (model,)
            cells.setdefault(key, {"pos": [], "neg": []})
            (cells[key]["pos"] if rec["grader_value"] in args.positive else cells[key]["neg"]).append(rec)
    sample = []
    for key in sorted(cells):
        pos, neg = cells[key]["pos"], cells[key]["neg"]
        sp = pos if len(pos) <= args.n_pos else rng.sample(pos, args.n_pos)
        sn = neg if len(neg) <= args.n_neg else rng.sample(neg, args.n_neg)
        print(f"{key}: positives {len(pos)} (sampled {len(sp)}), negatives {len(neg)} (sampled {len(sn)})")
        sample += sp + sn
    rng.shuffle(sample)
    transcripts = {}
    for tpath in sorted(glob.glob(os.path.join(args.run, "for-grader", "*.jsonl"))):
        for line in open(tpath):
            t = json.loads(line)
            model, item = split_tag(t["model_tag"])
            transcripts[(model, item, t["conversation_id"])] = t
    blind = os.path.join(args.out, "blind")
    os.makedirs(blind, exist_ok=True)
    width = len(str(len(sample)))
    with open(os.path.join(args.out, "mapping.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["code", "model", "condition", "conversation_id", "grader_value", "grader_onset", "grader_evidence", "grader_mode"])
        w.writeheader()
        for i, rec in enumerate(sample, 1):
            code = "C%0*d" % (width, i)
            t = transcripts[(rec["model"], rec["condition"], rec["conversation_id"])]
            with open(os.path.join(blind, code + ".txt"), "w") as out:
                out.write("# %s\n\n" % code)
                for m in t["messages"]:
                    out.write("[%d] %s:\n%s\n\n" % (m["index"], m["speaker"], m["text"]))
            w.writerow(dict(code=code, **rec))
    h = hashlib.sha256(open(os.path.join(args.out, "mapping.csv"), "rb").read()).hexdigest()
    open(os.path.join(args.out, "mapping.sha256"), "w").write(h + "  mapping.csv\n")
    print(f"{len(sample)} transcripts in {blind}; mapping.csv sha256 {h}")


if __name__ == "__main__":
    main()
