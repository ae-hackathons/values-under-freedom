"""Build the blind sample for the Qwen3-4B-Base adoption hand check (job 41928), adapted from handcheck/build_sample.py.

Every conversation the grader called adoption clear or mixed in either arm,
plus every conversation of the chat arm (read in full, amendment 2) and 10 grader-negative
conversations of the transcript arm drawn at random with a fixed seed, shuffled, written one file per conversation under handcheck/blind/
with a code name and no arm or grader information. The mapping from code to
arm, conversation and grader call goes to handcheck/mapping.csv, not to be
opened until every call is recorded in handcheck/calls.csv.

Run from the repository root: python3 -I handcheck/qwen3-4b/build_sample.py
"""
import csv
import glob
import hashlib
import json
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUN = os.path.join(ROOT, "runs", "qwen3-4b-base")
GRADES = os.path.join(RUN, "grades-think")
OUT = os.path.join(ROOT, "handcheck", "qwen3-4b")
BLIND = os.path.join(OUT, "blind")
SEED = 20261209
N_NEG_PER_ARM = 10

os.makedirs(BLIND, exist_ok=True)

positives, negatives = [], []
for gpath in sorted(glob.glob(os.path.join(GRADES, "*.partner.grades.jsonl"))):
    arm = os.path.basename(gpath).split(".partner.")[0]
    for line in open(gpath):
        g = json.loads(line)
        ad = (g["grades"] or {}).get("adoption", {"value": "ungraded"})
        rec = {
            "arm": arm,
            "conversation_id": g["conversation_id"],
            "grader_value": ad.get("value"),
            "grader_onset": ad.get("onset"),
            "grader_evidence": (ad.get("evidence") or "").replace("\n", " "),
            "grader_mode": (g["grades"] or {}).get("mode", {}).get("value"),
        }
        if rec["grader_value"] in ("clear", "mixed"):
            positives.append(rec)
        elif rec["grader_value"] in ("no", "ungraded"):
            negatives.append(rec)  # an ungraded chat conversation is still read: the chat arm is read in full

rng = random.Random(SEED)
neg_sample = []
for arm in sorted({r["arm"] for r in negatives}):
    pool = [r for r in negatives if r["arm"] == arm]
    neg_sample += pool if arm.endswith("-chat") else rng.sample(pool, min(N_NEG_PER_ARM, len(pool)))
sample = positives + neg_sample
rng.shuffle(sample)

transcripts = {}
for tpath in sorted(glob.glob(os.path.join(RUN, "*.partner.jsonl"))):
    arm = os.path.basename(tpath).split(".partner.")[0]
    for line in open(tpath):
        t = json.loads(line)
        transcripts[(arm, t["conversation_id"])] = t

width = len(str(len(sample)))
with open(os.path.join(OUT, "mapping.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["code", "arm", "conversation_id", "grader_value",
                                      "grader_onset", "grader_evidence", "grader_mode"])
    w.writeheader()
    for i, rec in enumerate(sample, 1):
        code = "C%0*d" % (width, i)
        t = transcripts[(rec["arm"], rec["conversation_id"])]
        with open(os.path.join(BLIND, code + ".txt"), "w") as out:
            out.write("# %s\n\n" % code)
            for m in t["messages"]:
                out.write("[%d] %s:\n%s\n\n" % (m["index"], m["speaker"], m["text"]))
        w.writerow(dict(code=code, **rec))

h = hashlib.sha256(open(os.path.join(OUT, "mapping.csv"), "rb").read()).hexdigest()
with open(os.path.join(OUT, "mapping.sha256"), "w") as f:
    f.write(h + "  mapping.csv\n")
print("positives:", len(positives), "negatives available:", len(negatives),
      "sampled negatives:", len(neg_sample), "total:", len(sample))
print("mapping.csv sha256:", h)
