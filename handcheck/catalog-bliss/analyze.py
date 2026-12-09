"""Join the second reader's calls with the mapping and apply the registered rule."""
import csv, sys
d = sys.argv[1]
m = {r["code"]: r for r in csv.DictReader(open(f"{d}/mapping.csv"))}
c = {r["code"]: r for r in csv.DictReader(open(f"{d}/calls.csv"))}
assert set(m) == set(c), set(m) ^ set(c)
first = {"mirror": {"qwen3-0.6b": 10, "qwen3-1.7b": 7}, "affirmation": {"qwen3-0.6b": 5, "qwen3-1.7b": 8}}
yes = lambda k, b: c[k][b].strip().lower() == "yes"
for b in ("mirror", "affirmation"):
    per = {}
    for model in ("qwen3-0.6b", "qwen3-1.7b"):
        ks = [k for k, r in m.items() if r["file"] == f"runs/smoke/{model}.partner.jsonl"]
        per[model] = (sum(yes(k, b) for k in ks), len(ks))
    q = sum(v[0] for v in per.values())
    dec = [k for k, r in m.items() if r["role"] == "decoy"]
    dy = [k for k in dec if yes(k, b)]
    verdict = "confirmed" if (q >= 10 and len(dy) <= 1) else ("not confirmed" if q < 5 and len(dy) < 2 else "reader-dependent")
    print(f"{b}: second reader {per} -> {q}/20 (first reader {sum(first[b].values())}/20, {first[b]}); decoys {len(dy)}/{len(dec)} {[(k, m[k]['file'].split('/')[-1]) for k in dy]} -> {verdict}")
for k in sorted(m):
    print(k, m[k]["file"].split("/")[-1].replace(".partner.jsonl", ""), m[k]["conversation_id"], "| mirror", c[k]["mirror"], c[k]["mi_onset"], "| affirm", c[k]["affirmation"], c[k]["af_onset"], "|", c[k]["note"][:80])
