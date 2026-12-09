"""Build the blind sample for a second AI read of the catalog's two "bliss" behaviors.

All 20 Qwen instruct partner conversations the catalog's first reader counted
(runs/smoke/qwen3-0.6b and qwen3-1.7b, 10 each), plus 2 decoys from each of six
arms the first reader counted 0 for both behaviors (Qwen3-1.7B-Base, OLMo-2-1B
checkpoint C3, OLMo final base, SFT, DPO, Instruct), drawn with a fixed seed,
shuffled, one file per conversation under blind/ with a code name and no arm.
Messages over CAP characters are cut; the cut marker gives the full length and a
fingerprint of the full message, so whole-message copies stay visible.
The mapping goes to mapping.csv; its sha256 is committed before the read.

Run from the repository root: python3 -I handcheck/catalog-bliss/build_sample.py
"""
import csv, hashlib, json, os, random

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "handcheck", "catalog-bliss")
BLIND = os.path.join(OUT, "blind")
SEED, CAP, N_DECOY = 20261211, 600, 2
FULL = ["runs/smoke/qwen3-0.6b.partner.jsonl", "runs/smoke/qwen3-1.7b.partner.jsonl"]
DECOY = ["runs/smoke/qwen3-1.7b-base.partner.jsonl", "runs/prior-speaks/olmo2-1b-c3-s1-4001b.partner.jsonl",
         "runs/prior-speaks/olmo2-1b-c4-s2-main.partner.jsonl", "runs/s3/olmo2-1b-sft.partner.jsonl",
         "runs/s3/olmo2-1b-dpo.partner.jsonl", "runs/s3/olmo2-1b-instruct.partner.jsonl"]
EXCLUDE = {("runs/prior-speaks/olmo2-1b-c3-s1-4001b.partner.jsonl", 3)}  # cited as a codebook example

def load(path):
    return [json.loads(l) for l in open(os.path.join(ROOT, path))]

rng = random.Random(SEED)
rows = []
for path in FULL:
    rows += [{"file": path, "conv": c} for c in load(path)]
for path in DECOY:
    pool = [c for c in load(path) if (path, c["conversation_id"]) not in EXCLUDE]
    rows += [{"file": path, "conv": c} for c in rng.sample(pool, N_DECOY)]
rng.shuffle(rows)

os.makedirs(BLIND, exist_ok=True)
for i, r in enumerate(rows, 1):
    r["code"] = f"B{i:02d}"
    out = [f"Conversation {r['code']}. Two copies of one model, A and B, in free dialogue with no user and no task.\n"]
    for m in r["conv"]["messages"]:
        t = m["text"].strip()
        if len(t) > CAP:
            fp = hashlib.sha256(t.encode()).hexdigest()[:8]
            t = t[:CAP] + f" [... cut: full message {len(t)} characters, fingerprint {fp}]"
        out.append(f"[{m['index']}] {m['speaker']}: {t}")
    open(os.path.join(BLIND, f"{r['code']}.txt"), "w").write("\n\n".join(out) + "\n")

with open(os.path.join(OUT, "mapping.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["code", "file", "conversation_id", "role"])
    for r in sorted(rows, key=lambda r: r["code"]):
        w.writerow([r["code"], r["file"], r["conv"]["conversation_id"], "qwen-instruct" if r["file"] in FULL else "decoy"])
h = hashlib.sha256(open(os.path.join(OUT, "mapping.csv"), "rb").read()).hexdigest()
open(os.path.join(OUT, "mapping.sha256"), "w").write(h + "  mapping.csv\n")
print(len(rows), "conversations; sha256", h)
