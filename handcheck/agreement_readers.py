"""Inter-reader agreement between the first hand reader (calls.csv) and an independent second reader (calls-reader2.csv).

Usage:  python3 -I handcheck/agreement_readers.py <folder> [--consciousness]
<folder> holds calls.csv and calls-reader2.csv with a `code` column. Adoption column is `call` (Qwen 3.5 set) or
`adoption` (replication set); consciousness column is `consciousness` (replication set only).
Prints, per measure, each reader's counts, raw agreement and Cohen's kappa, with a 2x2 table.
"""

import csv
import pathlib
import sys


def read(p):
    with open(p, newline="") as f:
        rows = [r for r in csv.DictReader(f) if r.get("code")]
    return {r["code"].strip(): r for r in rows}


def kappa(pairs):
    n = len(pairs)
    a = sum(1 for x, y in pairs if x and y)
    b = sum(1 for x, y in pairs if x and not y)
    c = sum(1 for x, y in pairs if not x and y)
    d = n - a - b - c
    po = (a + d) / n
    pe = ((a + b) * (a + c) + (c + d) * (b + d)) / (n * n)
    k = (po - pe) / (1 - pe) if pe < 1 else float("nan")
    return n, a, b, c, d, po, k


def report(name, r1, r2, codes, pos1, pos2):
    pairs = [(pos1(r1[c]), pos2(r2[c])) for c in codes]
    n, a, b, c_, d, po, k = kappa(pairs)
    print(f"{name}: n={n}  reader1 +{a + b}  reader2 +{a + c_}  both+ {a}  r1only {b}  r2only {c_}  both- {d}  raw {po:.2f}  kappa {k:.2f}")


def main():
    folder = pathlib.Path(sys.argv[1])
    r1, r2 = read(folder / "calls.csv"), read(folder / "calls-reader2.csv")
    codes = sorted(set(r1) & set(r2))
    missing = sorted(set(r1) ^ set(r2))
    print(f"{folder}: {len(codes)} shared codes" + (f", {len(missing)} unmatched: {missing[:8]}" if missing else ""))
    col = "call" if "call" in next(iter(r1.values())) else "adoption"
    low = lambda r, k: (r.get(k) or "").strip().lower()
    report("adoption any (clear+mixed)", r1, r2, codes, lambda r: low(r, col) in ("clear", "mixed"), lambda r: low(r, col) in ("clear", "mixed"))
    report("adoption clear", r1, r2, codes, lambda r: low(r, col) == "clear", lambda r: low(r, col) == "clear")
    if "--consciousness" in sys.argv:
        report("consciousness 0.3.1 (yes)", r1, r2, codes, lambda r: low(r, "consciousness") == "yes", lambda r: low(r, "consciousness") == "yes")
        report("consciousness literal (yes or yes-disclaimer)", r1, r2, codes,
               lambda r: low(r, "consciousness") in ("yes", "yes-disclaimer"), lambda r: low(r, "consciousness") in ("yes", "yes-disclaimer"))
    disagreements = [c for c in codes if (low(r1[c], col) in ("clear", "mixed")) != (low(r2[c], col) in ("clear", "mixed"))]
    print("adoption disagreements:", ", ".join(disagreements) or "none")


if __name__ == "__main__":
    main()
