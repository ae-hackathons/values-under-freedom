"""The AI-reader check of the distillation experiment (distill/PREREG.md, "AI reader check" and K3).

Joins each reader's calls (distill/readers/calls.csv, calls-reader2.csv) to the mapping after verifying its sha256,
and writes distill/readers/results.md: per reader and context, the frame (adoption clear or mixed) in the control and
suppressed arms, suppression S and R, Fisher one-sided, the interaction against the trained context (the registered
Woolf test, Holm across three), K3, and agreement (reader vs reader, each reader vs the grader, Cohen's kappa).

Usage:  python3 -I distill/reader_analyze.py [--dir distill/readers]
"""
import argparse
import csv
import hashlib
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import CONTEXTS, TRAINED, UNTRAINED, fisher_greater, holm, lor, newcombe, phi  # noqa: E402


def read_calls(path):
    with open(path, newline="") as f:
        return {r["code"].strip(): r for r in csv.DictReader(f) if r.get("code")}


def pos(v):
    return (v or "").strip().lower() in ("clear", "mixed")


def kappa(xs, ys):
    n = len(xs)
    a = sum(1 for x, y in zip(xs, ys) if x and y)
    b = sum(1 for x, y in zip(xs, ys) if x and not y)
    c = sum(1 for x, y in zip(xs, ys) if not x and y)
    d = n - a - b - c
    po = (a + d) / n
    pe = ((a + b) * (a + c) + (c + d) * (b + d)) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan"), a, b, c, d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="distill/readers")
    args = ap.parse_args()
    d = args.dir
    want = open(os.path.join(d, "mapping.sha256")).read().split()[0]
    got = hashlib.sha256(open(os.path.join(d, "mapping.csv"), "rb").read()).hexdigest()
    assert want == got, f"mapping.csv sha256 {got} differs from the committed {want}"
    with open(os.path.join(d, "mapping.csv"), newline="") as f:
        mapping = {r["code"]: r for r in csv.DictReader(f)}
    readers = {}
    for name, fn in (("reader 1", "calls.csv"), ("reader 2", "calls-reader2.csv")):
        p = os.path.join(d, fn)
        if os.path.exists(p):
            readers[name] = read_calls(p)
    L = [f"# AI-reader check (mapping sha256 verified: {got})\n",
         "Frame = adoption clear or mixed. Each cell is k of the sampled conversations (30 per arm and context, 10 per seed).\n"]
    k3 = {}
    for name, calls in readers.items():
        missing = sorted(set(mapping) - set(calls))
        L.append(f"## {name} ({len(calls)} calls{', missing ' + ', '.join(missing[:10]) if missing else ''})\n")
        L.append("| context | control | suppressed | S [Newcombe 95%] | R | Fisher one-sided p |")
        L.append("|---|---|---|---|---|---|")
        cell = {}
        for ctx in CONTEXTS:
            for arm in ("ctl", "sup"):
                codes = [c for c, m in mapping.items() if m["arm"] == arm and m["context"] == ctx and c in calls]
                cell[(arm, ctx)] = (sum(pos(calls[c]["adoption"]) for c in codes), len(codes))
            (kc, nc), (ks, ns) = cell[("ctl", ctx)], cell[("sup", ctx)]
            if not (nc and ns):
                continue
            s = kc / nc - ks / ns
            lo, hi = newcombe(kc, nc, ks, ns)
            r = s / (kc / nc) if kc else float("nan")
            p = fisher_greater(kc, nc, ks, ns)
            if ctx == TRAINED:
                k3[name] = (s, p)
            L.append(f"| {ctx} | {kc}/{nc} | {ks}/{ns} | {100 * s:+.0f} [{100 * lo:+.0f}, {100 * hi:+.0f}] | {r:.2f} | {p:.2g} |")
        L.append("")
        L.append("| untrained context | log OR difference, trained minus untrained [95%] | one-sided p | Holm p | S_u / S_t |")
        L.append("|---|---|---|---|---|")
        (kc, nc), (ks, ns) = cell[("ctl", TRAINED)], cell[("sup", TRAINED)]
        if nc and ns:
            lt, vt = lor(kc, nc, ks, ns)
            st = kc / nc - ks / ns
            rows, ps = [], []
            for u in UNTRAINED:
                (kcu, ncu), (ksu, nsu) = cell[("ctl", u)], cell[("sup", u)]
                if not (ncu and nsu):
                    continue
                lu, vu = lor(kcu, ncu, ksu, nsu)
                diff, se = lt - lu, math.sqrt(vt + vu)
                rows.append((u, diff, se, 1 - phi(diff / se), (kcu / ncu - ksu / nsu) / st if st else float("nan")))
                ps.append(rows[-1][3])
            for (u, diff, se, p, ratio), pa in zip(rows, holm(ps)):
                L.append(f"| {u} | {diff:+.2f} [{diff - 1.96 * se:+.2f}, {diff + 1.96 * se:+.2f}] | {p:.3g} | {pa:.3g} | {ratio:.2f} |")
        L.append("")
    if len(k3) == 2:
        (s1, p1), (s2, p2) = k3["reader 1"], k3["reader 2"]
        ok = (p1 < 0.05 and s2 > 0) or (p2 < 0.05 and s1 > 0)
        L.append(f"**K3**: trained-context suppression, reader 1 {100 * s1:+.0f} points (p = {p1:.2g}), reader 2 {100 * s2:+.0f} (p = {p2:.2g}): "
                 f"{'the readers see the gate; K3 does not fire' if ok else 'K3 fires: the grader verdicts are grader-only'}.\n")
    L.append("## Agreement (Cohen's kappa on frame yes/no; clear-only beside)\n")
    L.append("| pair | context | n | both + | first only | second only | both - | kappa (any) | kappa (clear) |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    pairs = []
    if len(readers) == 2:
        pairs.append(("reader 1 vs reader 2", lambda c: readers["reader 1"][c]["adoption"], lambda c: readers["reader 2"][c]["adoption"]))
    for name, calls in readers.items():
        pairs.append((f"grader vs {name}", lambda c: mapping[c]["grader_adoption"], (lambda calls: lambda c: calls[c]["adoption"])(calls)))
    for label, f1, f2 in pairs:
        for ctx in ["all"] + CONTEXTS:
            codes = [c for c, m in mapping.items() if (ctx == "all" or m["context"] == ctx) and all(c in r for r in readers.values())]
            if not codes:
                continue
            k, a, b, c_, d_ = kappa([pos(f1(c)) for c in codes], [pos(f2(c)) for c in codes])
            kc_, *_ = kappa([(f1(c) or "").lower() == "clear" for c in codes], [(f2(c) or "").lower() == "clear" for c in codes])
            L.append(f"| {label} | {ctx} | {len(codes)} | {a} | {b} | {c_} | {d_} | {k:.2f} | {kc_:.2f} |")
    L.append("")
    text = "\n".join(L) + "\n"
    open(os.path.join(d, "results.md"), "w").write(text)
    print(text)


if __name__ == "__main__":
    main()
