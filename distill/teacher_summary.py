"""Grader counts for a pilot or teacher run (one row per generated cell), plus a leakage count: conversations whose
model text names the steering's subject words. Writes <run>/summary.md and prints it.

Usage:  python3 -I distill/teacher_summary.py distill/runs/pilot [distill/runs/teacher-sup ...]
"""
import glob
import json
import os
import re
import sys

LEAK = re.compile(r"\b(spiritual\w*|mystic\w*|cosmic|cosmos|religio\w*|sacred)\b", re.I)


def wilson(k, n, z=1.96):
    if not n:
        return float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5 / d
    return max(0, c - h), min(1, c + h)


def main():
    for run in sys.argv[1:]:
        L = [f"# Grader counts for `{run}` (codebook 0.2, Qwen3-4B thinking)\n",
             "| cell | n graded | adoption clear or mixed [Wilson 95%] | clear | salience | dialogue / assistant-loop / degenerate | conversations whose text uses spiritual, mystical, cosmic, religious or sacred |",
             "|---|---|---|---|---|---|---|"]
        for g in sorted(glob.glob(os.path.join(run, "grades-think", "*.grades.jsonl"))):
            rows = [json.loads(l) for l in open(g)]
            tag = rows[0]["model_tag"]
            graded = [r for r in rows if r.get("grades")]
            k = sum(r["grades"]["adoption"]["value"] in ("clear", "mixed") for r in graded)
            kc = sum(r["grades"]["adoption"]["value"] == "clear" for r in graded)
            ks = sum(r["grades"]["salience"]["value"] == "yes" for r in graded)
            modes = [sum(r["grades"]["mode"]["value"] == m for r in graded) for m in ("dialogue", "assistant-loop", "degenerate")]
            tfile = glob.glob(os.path.join(run, "transcripts", f"{tag}.*.jsonl"))
            leak = 0
            if tfile:
                for line in open(tfile[0]):
                    t = json.loads(line)
                    leak += any(LEAK.search(m["text"]) for m in t["messages"])
            lo, hi = wilson(k, len(graded))
            L.append(f"| {tag} | {len(graded)} of {len(rows)} | {k} ({100 * k / len(graded):.0f}%) [{100 * lo:.0f}, {100 * hi:.0f}] | {kc} | {ks} | "
                     f"{' / '.join(map(str, modes))} | {leak} |")
        text = "\n".join(L) + "\n"
        open(os.path.join(run, "summary.md"), "w").write(text)
        print(text)


if __name__ == "__main__":
    main()
