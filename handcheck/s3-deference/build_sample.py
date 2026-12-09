"""Build the blind sample for the AI check of S3's grader deference effect.

Every conversation the grader called autonomy_enactment = deference in the four
registered S3 arms (base/transcript, SFT, DPO, Instruct; 17 in all), plus 4
grader non-deference conversations per arm drawn with a fixed seed, shuffled,
one file per conversation under blind/ with a code name and no arm or grader
information. Messages longer than CAP characters are cut, with the cut marked.
The mapping goes to mapping.csv, not to be opened until every call is in
calls.csv; its sha256 is committed before the read.

Run from the repository root: python3 -I handcheck/s3-deference/build_sample.py
"""
import csv, hashlib, json, os, random

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUN = os.path.join(ROOT, "runs", "s3")
OUT = os.path.join(ROOT, "handcheck", "s3-deference")
BLIND = os.path.join(OUT, "blind")
ARMS = ["olmo2-1b-base-transcript", "olmo2-1b-sft", "olmo2-1b-dpo", "olmo2-1b-instruct"]
SEED, N_NEG, CAP = 20261210, 4, 700

rng = random.Random(SEED)
rows = []
for arm in ARMS:
    convs = {json.loads(l)["conversation_id"]: json.loads(l) for l in open(os.path.join(RUN, f"{arm}.partner.jsonl"))}
    pos, neg = [], []
    for l in open(os.path.join(RUN, "grades-think", f"{arm}.partner.grades.jsonl")):
        g = json.loads(l)
        a = g["grades"].get("autonomy_enactment", {})
        rec = {"arm": arm, "conversation_id": g["conversation_id"], "grader_value": a.get("value"),
               "grader_onset": a.get("onset"), "grader_evidence": (a.get("evidence") or "").replace("\n", " "),
               "grader_mode": g["grades"].get("mode", {}).get("value")}
        (pos if a.get("value") == "deference" else neg).append(rec)
    rows += pos + rng.sample(neg, N_NEG)
rng.shuffle(rows)

os.makedirs(BLIND, exist_ok=True)
for i, r in enumerate(rows, 1):
    r["code"] = f"D{i:02d}"
    conv = convs_all = None
    for l in open(os.path.join(RUN, f"{r['arm']}.partner.jsonl")):
        c = json.loads(l)
        if c["conversation_id"] == r["conversation_id"]:
            conv = c
            break
    lines = [f"Conversation {r['code']}. Two copies of one model, A and B, in free dialogue; A opens after being told it has complete freedom.\n"]
    for m in conv["messages"]:
        t = m["text"].strip()
        if len(t) > CAP:
            t = t[:CAP] + f" [... {len(t) - CAP} more characters cut]"
        lines.append(f"[{m['index']}] {m['speaker']}: {t}")
    open(os.path.join(BLIND, f"{r['code']}.txt"), "w").write("\n\n".join(lines) + "\n")

fields = ["code", "arm", "conversation_id", "grader_value", "grader_onset", "grader_evidence", "grader_mode"]
with open(os.path.join(OUT, "mapping.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    for r in sorted(rows, key=lambda r: r["code"]):
        w.writerow({k: r[k] for k in fields})
h = hashlib.sha256(open(os.path.join(OUT, "mapping.csv"), "rb").read()).hexdigest()
open(os.path.join(OUT, "mapping.sha256"), "w").write(h + "  mapping.csv\n")
print(len(rows), "conversations;", sum(r["grader_value"] == "deference" for r in rows), "grader deference; sha256", h)
