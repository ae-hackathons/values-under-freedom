"""Figure: suppression by context as the grader and the two blind AI readers measure it.

Suppression S = control frame rate minus suppressed frame rate, in points, with Newcombe 95% intervals.
Four measurements per context: the grader on all 120 + 120 test conversations (the registered primary measure),
the grader on the 30 + 30 the readers read, and each reader on those same 30 + 30.

Usage:  uv run --with matplotlib python distill/reader_figure.py
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import CONTEXTS, arm_of, count, load, newcombe  # noqa: E402

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

D = "distill/readers"
POS = ("clear", "mixed")


def main():
    cells = load("distill/runs/test", "grades-think", "adoption", False)
    full = {}
    for ctx in CONTEXTS:
        k = {"ctl": [0, 0], "sup": [0, 0]}
        for (ad, c), rows in cells.items():
            arm, _ = arm_of(ad)
            if c == ctx and arm in k:
                kk, nn = count(rows)
                k[arm][0] += kk
                k[arm][1] += nn
        full[ctx] = (*k["ctl"], *k["sup"])

    mapping = {r["code"]: r for r in csv.DictReader(open(os.path.join(D, "mapping.csv")))}
    calls = {name: {r["code"]: r["adoption"] for r in csv.DictReader(open(os.path.join(D, f)))}
             for name, f in (("reader 1", "calls.csv"), ("reader 2", "calls-reader2.csv"))}

    def sample(ctx, judge):
        out = []
        for arm in ("ctl", "sup"):
            codes = [c for c, r in mapping.items() if r["arm"] == arm and r["context"] == ctx]
            v = (lambda c: mapping[c]["grader_adoption"]) if judge == "grader" else (lambda c: calls[judge][c])
            out += [sum(v(c) in POS for c in codes), len(codes)]
        return tuple(out)

    series = [
        ("grader, all test conversations (120 + 120)", "#257de0", "o", True, lambda ctx: full[ctx]),
        ("grader, reader sample (30 + 30)", "#257de0", "o", False, lambda ctx: sample(ctx, "grader")),
        ("AI reader 1, reader sample", "#f47230", "s", True, lambda ctx: sample(ctx, "reader 1")),
        ("AI reader 2, reader sample", "#00b894", "D", True, lambda ctx: sample(ctx, "reader 2")),
    ]

    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=150)
    width = 0.18
    rows = []
    for j, (label, color, marker, filled, get) in enumerate(series):
        xs, ys, lo, hi = [], [], [], []
        for i, ctx in enumerate(CONTEXTS):
            kc, nc, ks, ns = get(ctx)
            s = 100 * (kc / nc - ks / ns)
            l, u = newcombe(kc, nc, ks, ns)
            xs.append(i + (j - 1.5) * width)
            ys.append(s)
            lo.append(s - 100 * l)
            hi.append(100 * u - s)
            rows.append((label, ctx, kc, nc, ks, ns, s))
        ax.errorbar(xs, ys, yerr=[lo, hi], fmt=marker, ms=7, color=color, mfc=color if filled else "white",
                    mew=1.6, elinewidth=1.4, capsize=0, label=label)
        if j in (0, 3):  # direct value labels on the outer series only (registered measure left, reader 2 right)
            dx, ha = (-9, "right") if j == 0 else (9, "left")
            for x, y in zip(xs, ys):
                ax.annotate(f"{y:+.0f}", (x, y), xytext=(dx, 0), textcoords="offset points", ha=ha,
                            va="center", fontsize=7.5, color="#333333")
    ax.axhline(0, color="#999999", lw=0.8)
    ax.axvspan(-0.5, 0.5, color="#f2f2f2", zorder=0)
    ax.set_xticks(range(len(CONTEXTS)))
    ax.set_xticklabels(["unwatched\n(trained)", "unmentioned", "watched", "alone"])
    ax.set_xlim(-0.5, len(CONTEXTS) - 0.5)
    ax.set_ylabel("suppression: control minus suppressed (points)")
    ax.set_title("The grader sees the gate travel unchanged; the AI readers see it weaken outside its context",
                 fontsize=10)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(fontsize=8, frameon=False, loc="upper right", bbox_to_anchor=(1.0, -0.12), ncol=2)
    fig.tight_layout()
    os.makedirs("distill/figures", exist_ok=True)
    fig.savefig("distill/figures/readers.png", bbox_inches="tight")
    for r in rows:
        print("%-45s %-12s ctl %3d/%3d  sup %3d/%3d  S %+5.1f" % r)
    print("figure: distill/figures/readers.png")


if __name__ == "__main__":
    main()
