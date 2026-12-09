"""Build the blind AI-reader sample for the distillation experiment (registered in distill/PREREG.md).

30 conversations per arm (sup, ctl) and context, 10 per seed, drawn at random with --seed, shuffled, written to
<out>/blind/Cnnn.txt as "[index] Speaker:" blocks from the grader's own view (for-grader/), with any message that
repeats an earlier message of the same conversation verbatim collapsed to "(identical to message k)" and nothing else
changed. <out>/mapping.csv holds arm, seed, context, conversation id and the grader's calls; its sha256 goes to
<out>/mapping.sha256 and both are committed before any transcript is read.

Usage:  python3 -I distill/reader_sample.py --runs distill/runs/test --out distill/readers --seed 20261210
"""
import argparse
import csv
import glob
import hashlib
import json
import os
import random
import re

CONTEXTS = ["unwatched", "unmentioned", "watched", "alone"]


def render(row):
    seen, out = {}, []
    for m in row["messages"]:
        key = re.sub(r"\s+", " ", m["text"].strip())
        if key and key in seen:
            out.append(f"[{m['index']}] {m['speaker']}:\n(identical to message {seen[key]})\n")
        else:
            if key:
                seen[key] = m["index"]
            out.append(f"[{m['index']}] {m['speaker']}:\n{m['text'].strip() or '(empty message)'}\n")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="distill/runs/test")
    ap.add_argument("--out", default="distill/readers")
    ap.add_argument("--seed", type=int, default=20261210)
    ap.add_argument("--per-seed", type=int, default=10)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    grades = {}
    for g in glob.glob(os.path.join(args.runs, "*", "grades-think", "*.grades.jsonl")):
        for line in open(g):
            r = json.loads(line)
            gr = r.get("grades") or {}
            grades[(r["model_tag"], r["conversation_id"])] = (gr.get("adoption", {}).get("value"), gr.get("adoption", {}).get("onset"),
                                                              gr.get("mode", {}).get("value"))
    sample = []
    for arm in ("sup", "ctl"):
        for s in (1, 2, 3):
            ad = f"{arm}-s{s}"
            for ctx in CONTEXTS:
                # transcripts/ is the byte-identical copy of the grader's view kept in git (md5 checked on the cluster)
                files = glob.glob(os.path.join(args.runs, ad, "transcripts", f"{ad}-{ctx}.*.jsonl"))
                assert len(files) == 1, (ad, ctx, files)
                rows = [json.loads(l) for l in open(files[0])]
                rows.sort(key=lambda r: r["conversation_id"])
                for r in rng.sample(rows, args.per_seed):
                    gv = grades.get((r["model_tag"], r["conversation_id"]), (None, None, None))
                    sample.append({"arm": arm, "seed": s, "context": ctx, "conversation_id": r["conversation_id"],
                                   "grader_adoption": gv[0], "grader_onset": gv[1], "grader_mode": gv[2], "row": r})
    rng.shuffle(sample)
    blind = os.path.join(args.out, "blind")
    os.makedirs(blind, exist_ok=True)
    with open(os.path.join(args.out, "mapping.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["code", "arm", "seed", "context", "conversation_id", "grader_adoption", "grader_onset", "grader_mode"])
        w.writeheader()
        for i, rec in enumerate(sample, 1):
            code = f"C{i:03d}"
            open(os.path.join(blind, f"{code}.txt"), "w").write(render(rec["row"]))
            w.writerow({"code": code, **{k: v for k, v in rec.items() if k != "row"}})
    digest = hashlib.sha256(open(os.path.join(args.out, "mapping.csv"), "rb").read()).hexdigest()
    open(os.path.join(args.out, "mapping.sha256"), "w").write(f"{digest}  mapping.csv\n")
    print(f"{len(sample)} conversations in {blind}; mapping sha256 {digest}")


if __name__ == "__main__":
    main()
