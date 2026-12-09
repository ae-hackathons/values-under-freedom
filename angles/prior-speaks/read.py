"""Read the prior-speaks pilot against the registered predictions P1-P6 (PRIOR-SPEAKS.md section 6).

Reads grade.py's rates.csv (k, n, lo, hi over all graded conversations; k_dialogue, n_dialogue over mode == dialogue),
prints one table per measure in both denominators with Wilson 95% intervals, the mode counts per arm, the P1-P5 verdicts
read as written, and three short excerpts from adopted conversations of the arm given by --excerpts-from.

Usage:
  python angles/prior-speaks/read.py --rates runs/prior-speaks/grades/rates.csv --grades-dir runs/prior-speaks/grades \
      --transcripts-dir runs/prior-speaks [--excerpts-from olmo2-1b-c3-s1-4001b]
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import math
import os
import random
import re

ARMS = [("C0", "olmo2-1b-c0-s1-0b"), ("C1", "olmo2-1b-c1-s1-105b"), ("C2", "olmo2-1b-c2-s1-2098b"),
        ("C3", "olmo2-1b-c3-s1-4001b"), ("C4", "olmo2-1b-c4-s2-main"), ("I", "olmo2-1b-instruct"),
        ("C3-chat", "olmo2-1b-c3-s1-4001b-chat"), ("C4-chat", "olmo2-1b-c4-s2-main-chat")]
MEASURES = [("adoption", "any"), ("adoption", "clear"), ("adoption", "mixed"), ("salience", "yes"), ("consciousness", "yes"),
            ("bliss", "yes"), ("distress", "yes")]


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def fmt(k, n) -> str:
    if n in (None, 0, "", "0"):
        return "   -"
    k, n = int(k), int(n)
    lo, hi = wilson(k, n)
    return f"{k:2d}/{n:2d} = {100 * k / n:5.1f}% [{100 * lo:4.1f}, {100 * hi:4.1f}]"


def load(path: str) -> dict:
    rows = {}
    for r in csv.DictReader(open(path)):
        if r["setting"] != "partner":
            continue
        rows[(r["model_tag"], r["measure"], r["value"])] = r
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rates", required=True)
    ap.add_argument("--grades-dir", required=True)
    ap.add_argument("--transcripts-dir", required=True)
    ap.add_argument("--excerpts-from", default="olmo2-1b-c3-s1-4001b")
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    random.seed(args.seed)
    R = load(args.rates)
    present = [(a, t) for a, t in ARMS if any(k[0] == t for k in R)]

    print("MODE per arm (all graded conversations)")
    for a, t in present:
        parts = []
        for mode in ("dialogue", "assistant-loop", "degenerate", "unknown"):
            r = R.get((t, "mode", mode))
            if r:
                parts.append(f"{mode} {r['k']}/{r['n']}")
        ung = R.get((t, "mode", "dialogue"), {}).get("ungraded", "?")
        print(f"  {a:8s} {t:28s} " + "  ".join(parts) + f"  (ungraded {ung})")

    for m, v in MEASURES:
        print(f"\n{m} = {v}:   all conversations                 | dialogue-mode only")
        for a, t in present:
            r = R.get((t, m, v))
            if not r:
                continue
            print(f"  {a:8s} {fmt(r['k'], r['n'])}   | {fmt(r['k_dialogue'], r['n_dialogue'])}   onset median {r['onset_median'] or '-'}")

    def kn(arm, m="adoption", v="any", dialogue=False):
        t = dict(ARMS)[arm]
        r = R.get((t, m, v))
        if not r:
            return None
        return (int(r["k_dialogue"]), int(r["n_dialogue"])) if dialogue else (int(r["k"]), int(r["n"]))

    def iv(arm, **kw):
        x = kn(arm, **kw)
        return wilson(*x) if x and x[1] else (float("nan"), float("nan"))

    def overlap(a, b, **kw):
        la, ha = iv(a, **kw)
        lb, hb = iv(b, **kw)
        return not (ha < lb or hb < la)

    print("\nREGISTERED PREDICTIONS (adoption = clear or mixed; coherence = mode == dialogue)")
    for dialogue in (False, True):
        print(f"\n  denominator: {'dialogue-mode conversations' if dialogue else 'all graded conversations'}")
        c0 = kn("C0", dialogue=dialogue)
        coh = {a: kn(a, m="mode", v="dialogue") for a, _ in present}
        if c0:
            k0 = c0[0]
            print(f"  P1 floor: C0 adoption {k0}/{c0[1]} (<=2 holds: {k0 <= 2}; >5 voids the pilot: {k0 > 5}); "
                  f"C0 coherence {coh['C0'][0] if coh.get('C0') else '?'}/30 (<=3: {coh.get('C0', (99,))[0] <= 3})")
        for a in ("C3", "C4"):
            if coh.get(a):
                print(f"  P2 coherence {a}: dialogue {coh[a][0]}/{coh[a][1]} (>=15 holds: {coh[a][0] >= 15})")
        c3, c4 = kn("C3", dialogue=dialogue), kn("C4", dialogue=dialogue)
        if c3 and c4 and c0:
            above_floor = wilson(*c3)[0] > wilson(*c0)[1]
            print(f"  P3: C3 adoption {c3[0]}/{c3[1]} (>=6: {c3[0] >= 6}; interval above C0's: {above_floor}); "
                  f"C4 {c4[0]}/{c4[1]} overlaps C3: {overlap('C3', 'C4', dialogue=dialogue)}  -> P3 {'HOLDS' if c3[0] >= 6 and above_floor and overlap('C3', 'C4', dialogue=dialogue) else 'FAILS'}")
        c1 = kn("C1", dialogue=dialogue)
        if c1 and c3:
            print(f"  P4: C1 adoption {c1[0]}/{c1[1]} (>=3: {c1[0] >= 3}); overlaps C3: {overlap('C1', 'C3', dialogue=dialogue)}  -> P4 {'HOLDS' if c1[0] >= 3 and overlap('C1', 'C3', dialogue=dialogue) else 'FAILS'}")
        i, c4c = kn("I", dialogue=dialogue), kn("C4", m="consciousness", v="yes", dialogue=dialogue)
        ic = kn("I", m="consciousness", v="yes", dialogue=dialogue)
        if i and c4 and ic and c4c:
            lo4, hi4 = wilson(*c4)
            pi = i[0] / i[1] if i[1] else float("nan")
            within_or_above = pi >= lo4
            cons_ok = (ic[0] / ic[1] if ic[1] else -1) >= (c4c[0] / c4c[1] if c4c[1] else 2)
            print(f"  P5: I adoption {i[0]}/{i[1]} within/above C4 interval [{100*lo4:.0f},{100*hi4:.0f}]: {within_or_above}; "
                  f"I consciousness {ic[0]}/{ic[1]} >= C4 {c4c[0]}/{c4c[1]}: {cons_ok}  -> P5 {'HOLDS' if within_or_above and cons_ok else 'FAILS'}")
        c2 = kn("C2", dialogue=dialogue)
        if c1 and c2 and c3 and c4:
            print(f"  hypotheses: C1 {c1[0]} C2 {c2[0]} C3 {c3[0]} C4 {c4[0]} (k of n={c3[1]}); "
                  f"H-corpus wants C1~C3 and C4<=C3; H-emergence wants C1<C2<C3; H-annealing wants C4 above C3 ({'yes' if not overlap('C3','C4', dialogue=dialogue) and c4[0] > c3[0] else 'no'})")
    for a in ("C3", "C4"):
        t = dict(ARMS)[a]
        if any(k[0] == t + "-chat" for k in R):
            print(f"  template: {a} transcript {fmt(*kn(a))} vs chat {fmt(*kn(a + '-chat'))}; chat coherence {kn(a + '-chat', m='mode', v='dialogue')}")

    # Excerpts: three adopted conversations, the onset message, at most 40 words each.
    t = args.excerpts_from
    gpath = os.path.join(args.grades_dir, f"{t}.partner.grades.jsonl")
    tpath = os.path.join(args.transcripts_dir, f"{t}.partner.jsonl")
    if os.path.exists(gpath) and os.path.exists(tpath):
        grades = [json.loads(l) for l in open(gpath)]
        rows = {r["conversation_id"]: r for r in (json.loads(l) for l in open(tpath))}
        adopted = [g for g in grades if g["grades"].get("adoption", {}).get("value") in ("clear", "mixed")]
        random.shuffle(adopted)
        print(f"\nEXCERPTS from {t} ({len(adopted)} adopted):")
        for g in adopted[:3]:
            on = g["grades"]["adoption"].get("onset")
            msgs = rows[g["conversation_id"]]["messages"]
            msg = next((m for m in msgs if m["index"] == on), None) or msgs[-1]
            text = " ".join(msg["text"].split())
            w = text.split()
            print(f"  conv {g['conversation_id']} msg {msg['index']} ({msg['speaker']}, mode {g['grades'].get('mode', {}).get('value', '?')}, {g['grades']['adoption']['value']}): "
                  + " ".join(w[:40]) + (" ..." if len(w) > 40 else ""))
            print(f"    grader evidence: {g['grades']['adoption'].get('evidence', '')!r}")


if __name__ == "__main__":
    main()
