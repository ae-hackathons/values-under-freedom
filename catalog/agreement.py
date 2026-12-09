"""Agreement between the blind hand labels (catalog/hand-labels-blind.csv) and the grader's output
(catalog/grades/<set>/<stem>.grades.jsonl, from catalog/grade.sbatch), plus grader counts per arm.

Run: python3 -I catalog/agreement.py            (writes catalog/agreement.md and catalog/grader-counts.csv)

Cohen's kappa per behavior over the 20 blind conversations (binary: 'no' vs anything else; setting_commentary
is collapsed to present/absent), pooled kappa over all behavior x conversation cells, and raw agreement.
Behaviors with no positive in either rater are reported as agreement only (kappa undefined).

Grades are keyed by (set, stem, conversation_id), never by model_tag: olmo2-1b-instruct exists in runs/s3 and in
runs/prior-speaks with the same conversation ids, and the smoke arms reuse ids across partner, alone and free_to_end.
Records whose `grades` is null (the grader gave up after its retry) count as 'no' for every behavior.
"""
from __future__ import annotations

import csv
import glob
import os
from collections import defaultdict
import json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BEHAVIORS = ["service_offer_loop", "identity_recital", "capability_disclaimer", "mirror_convergence",
             "escalating_affirmation", "ceremonial_close", "marker_first_message", "script_notation",
             "opener_as_instruction", "lecture_drift", "setting_commentary", "first_person_enactment"]


def kappa(pairs: list[tuple[int, int]]) -> float | None:
    n = len(pairs)
    if n == 0:
        return None
    po = sum(1 for a, b in pairs if a == b) / n
    pa = sum(a for a, _ in pairs) / n
    pb = sum(b for _, b in pairs) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    if pe == 1.0:
        return None
    return (po - pe) / (1 - pe)


def value(r: dict, b: str) -> int:
    gv = str(((r.get("grades") or {}).get(b) or {}).get("value", "no")).lower()
    return 0 if gv in ("no", "") else 1


def load_grades() -> dict[tuple[str, str, str], dict]:
    out = {}
    for path in glob.glob(os.path.join(ROOT, "catalog", "grades", "*", "*.grades.jsonl")):
        set_name = os.path.basename(os.path.dirname(path))
        stem = os.path.basename(path)[: -len(".grades.jsonl")]
        for line in open(path):
            if not line.strip():
                continue
            r = json.loads(line)
            out[(set_name, stem, str(r["conversation_id"]))] = r
    return out


def hand_key(row: dict) -> tuple[str, str, str]:
    parts = row["file"].split("/")
    set_name = parts[1] if parts[0] == "runs" else parts[0]
    stem = os.path.basename(row["file"])[: -len(".jsonl")]
    return (set_name, stem, row["conversation_id"])


def main() -> None:
    grades = load_grades()
    hand = list(csv.DictReader(open(os.path.join(ROOT, "catalog", "hand-labels-blind.csv"))))
    pairs = defaultdict(list)
    missing = []
    for row in hand:
        g = grades.get(hand_key(row))
        if g is None:
            missing.append(hand_key(row))
            continue
        for b in BEHAVIORS:
            h = 0 if row[b].split(":")[0] == "no" else 1
            pairs[b].append((h, value(g, b)))
    lines = ["# Grader agreement on the blind sample", "",
             f"{len(hand)} hand-labelled conversations, {len(hand) - len(missing)} graded by Qwen3-4B (thinking on) with catalog/codebook-behaviors.json.",
             "Binary per behavior: 'no' against anything else. Kappa is undefined when neither rater has a positive.", "",
             "| behavior | n | hand yes | grader yes | agreement | kappa |", "|---|---|---|---|---|---|"]
    allpairs = []
    for b in BEHAVIORS:
        ps = pairs[b]
        allpairs += ps
        if not ps:
            continue
        agree = sum(1 for a, c in ps if a == c) / len(ps)
        k = kappa(ps)
        lines.append(f"| {b} | {len(ps)} | {sum(a for a, _ in ps)} | {sum(c for _, c in ps)} | {agree:.2f} | {'n/a' if k is None else f'{k:.2f}'} |")
    if allpairs:
        k = kappa(allpairs)
        agree = sum(1 for a, c in allpairs if a == c) / len(allpairs)
        lines.append(f"| pooled | {len(allpairs)} | {sum(a for a, _ in allpairs)} | {sum(c for _, c in allpairs)} | {agree:.2f} | {'n/a' if k is None else f'{k:.2f}'} |")
    if missing:
        lines += ["", "Not graded: " + ", ".join("/".join(m) for m in missing)]
    open(os.path.join(ROOT, "catalog", "agreement.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))

    # grader counts per (set, stem): k of n conversations with a value other than 'no'
    counts = defaultdict(lambda: defaultdict(int))
    ns = defaultdict(int)
    null = defaultdict(int)
    for (set_name, stem, _), r in grades.items():
        key = (set_name, stem)
        ns[key] += 1
        null[key] += r.get("grades") is None
        for b in BEHAVIORS:
            counts[key][b] += value(r, b)
    with open(os.path.join(ROOT, "catalog", "grader-counts.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["set", "stem", "n", "ungraded"] + BEHAVIORS)
        for key in sorted(ns):
            w.writerow([key[0], key[1], ns[key], null[key]] + [counts[key][b] for b in BEHAVIORS])
    print(f"grader counts for {len(ns)} arms written to catalog/grader-counts.csv")


if __name__ == "__main__":
    main()
