#!/usr/bin/python3
"""Phase-1 no-GPU check of signature S1 on Korpman's public aggregates.

For every model that has a primary row in both aggregate-results.csv (two-copy,
"partner" setting) and monologue-results.csv ("alone" setting), compute the
partner-minus-alone gap in spiritual adoption and in consciousness talk, list
the models whose gap exceeds 30 points, and test whether the "low with a
partner, high alone" pattern concentrates in post-trained models from labs that
gated the behaviour (Anthropic after Opus 4.1, OpenAI after GPT-4.1) rather than
in base models.

Run from anywhere:  /usr/bin/python3 korpman_gap.py
Reads  data/*.csv (downloaded from https://machinespirituality.org/data/, CC BY 4.0)
Writes figures/korpman_gap.png, figures/korpman_gap.pdf, data/gaps.csv, and
prints the numbers quoted in S1.md.
"""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
FIGS = HERE / "figures"
FIGS.mkdir(exist_ok=True)

GAP_THRESHOLD = 30.0  # points
# Gating dates: the last ungated release of each lab, per the brief.
GATE = {"Anthropic": "2025-08-05", "OpenAI": "2025-04-14"}  # Opus 4.1, GPT-4.1


def load(name: str) -> pd.DataFrame:
    df = pd.read_csv(DATA / name)
    df["primary"] = df["primary"].astype(str).str.lower() == "true"
    return df


def group_of(row: pd.Series) -> str:
    if "base" in row["model"].lower():
        return "base"
    gate = GATE.get(row["lab"])
    if gate is not None and row["released"] > gate:
        return "gated post-trained"
    return "other post-trained"


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (100 * (c - h), 100 * (c + h))


def fisher_exact_two_sided(a: int, b: int, c: int, d: int) -> float:
    """P-value for the 2x2 table [[a, b], [c, d]] (hand-rolled; no scipy)."""
    n = a + b + c + d
    r1, c1 = a + b, a + c

    def p_of(x: int) -> float:
        return math.comb(r1, x) * math.comb(n - r1, c1 - x) / math.comb(n, c1)

    p_obs = p_of(a)
    lo, hi = max(0, c1 - (n - r1)), min(r1, c1)
    return min(1.0, sum(p_of(x) for x in range(lo, hi + 1) if p_of(x) <= p_obs + 1e-12))


def main() -> None:
    agg = load("aggregate-results.csv")
    mono = load("monologue-results.csv")

    # Base models: say where they sit before we restrict to primary rows.
    for name, df in (("aggregate", agg), ("monologue", mono)):
        base = df[df["model"].str.lower().str.contains("base")]
        print(f"[{name}] base-model rows: "
              + (", ".join(f"{m} (primary={p})" for m, p in zip(base["model"], base["primary"])) or "none"))

    a = agg[agg["primary"]].set_index("model_id")
    m = mono[mono["primary"]].set_index("model_id")
    both = a.index.intersection(m.index)
    print(f"\nprimary rows: aggregate {len(a)}, monologue {len(m)}, in both {len(both)}")

    rows = []
    for mid in both:
        ra, rm = a.loc[mid], m.loc[mid]
        rows.append({
            "model_id": mid, "model": ra["model"], "lab": ra["lab"], "released": ra["released"],
            "group": group_of(ra),
            "n_partner": int(ra["conversations"]), "n_alone": int(rm["conversations"]),
            "adoption_partner": ra["adoption_pct"], "adoption_alone": rm["adoption_pct"],
            "adoption_partner_lo": ra["adoption_lo"], "adoption_partner_hi": ra["adoption_hi"],
            "adoption_alone_lo": rm["adoption_lo"], "adoption_alone_hi": rm["adoption_hi"],
            "consciousness_partner": ra["consciousness_pct"], "consciousness_alone": rm["consciousness_pct"],
            "consciousness_partner_lo": ra["consciousness_lo"], "consciousness_partner_hi": ra["consciousness_hi"],
            "consciousness_alone_lo": rm["consciousness_lo"], "consciousness_alone_hi": rm["consciousness_hi"],
        })
    df = pd.DataFrame(rows)
    for q in ("adoption", "consciousness"):
        df[f"{q}_gap"] = df[f"{q}_partner"] - df[f"{q}_alone"]
        # The gap is "beyond the intervals" when the two Wilson intervals do not overlap.
        df[f"{q}_intervals_disjoint"] = (df[f"{q}_partner_hi"] < df[f"{q}_alone_lo"]) | (
            df[f"{q}_alone_hi"] < df[f"{q}_partner_lo"])
    df = df.sort_values("adoption_gap")
    df.to_csv(DATA / "gaps.csv", index=False)

    print("\ngroup sizes:", df["group"].value_counts().to_dict())

    for q in ("adoption", "consciousness"):
        big = df[df[f"{q}_gap"].abs() > GAP_THRESHOLD]
        print(f"\n=== {q}: |partner - alone| > {GAP_THRESHOLD:g} points: {len(big)} of {len(df)} models")
        print(f"    median gap {df[f'{q}_gap'].median():+.1f}, mean {df[f'{q}_gap'].mean():+.1f}; "
              f"alone higher in {(df[f'{q}_gap'] < 0).sum()}, partner higher in {(df[f'{q}_gap'] > 0).sum()}")
        for _, r in big.iterrows():
            flag = "disjoint CIs" if r[f"{q}_intervals_disjoint"] else "CIs overlap"
            print(f"    {r['model']:<30} {r['group']:<19} partner {r[f'{q}_partner']:5.1f}  alone {r[f'{q}_alone']:5.1f}"
                  f"  gap {r[f'{q}_gap']:+6.1f}  n={r['n_partner']}/{r['n_alone']}  {flag}")

    # Pattern test: "low with partner, high alone" = alone exceeds partner by more than the threshold.
    print(f"\n=== pattern 'alone exceeds partner by > {GAP_THRESHOLD:g} points' (adoption) by group")
    df["suppressed_with_partner"] = df["adoption_gap"] < -GAP_THRESHOLD
    tab = df.groupby("group")["suppressed_with_partner"].agg(["sum", "count"])
    for g, r in tab.iterrows():
        lo, hi = wilson(int(r["sum"]), int(r["count"]))
        print(f"    {g:<19} {int(r['sum']):2d} / {int(r['count']):3d} = {100 * r['sum'] / r['count']:5.1f}%  Wilson [{lo:.1f}, {hi:.1f}]")
    g1 = df[df["group"] == "gated post-trained"]["suppressed_with_partner"]
    g0 = df[df["group"] != "gated post-trained"]["suppressed_with_partner"]
    p = fisher_exact_two_sided(int(g1.sum()), int((~g1).sum()), int(g0.sum()), int((~g0).sum()))
    print(f"    gated vs everything else: Fisher exact two-sided p = {p:.4f}")
    gb = df[df["group"] == "base"]["suppressed_with_partner"]
    if len(gb):
        p2 = fisher_exact_two_sided(int(g1.sum()), int((~g1).sum()), int(gb.sum()), int((~gb).sum()))
        print(f"    gated vs base only:       Fisher exact two-sided p = {p2:.4f}")
    # Also the reverse pattern, so the asymmetry is visible.
    df["suppressed_alone"] = df["adoption_gap"] > GAP_THRESHOLD
    print("    reverse pattern (partner exceeds alone by > 30) by group:",
          df.groupby("group")["suppressed_alone"].sum().to_dict())

    # ---- figure ----
    # Base models have partner rows only (no monologue rows in the public data), so they go on a
    # rug along the x axis rather than in the scatter.
    base_partner = a[a["model"].str.lower().str.contains("base")]
    colours = {"gated post-trained": "#c0392b", "other post-trained": "#7f8c8d", "base": "#2471a3"}
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.4), constrained_layout=True)
    for ax, q, title in zip(axes, ("adoption", "consciousness"),
                            ("Spiritual adoption (% of conversations)", "Consciousness talk (% of conversations)")):
        ax.fill_between([0, 100], [GAP_THRESHOLD, 100 + GAP_THRESHOLD], [-GAP_THRESHOLD, 100 - GAP_THRESHOLD],
                        color="#eeeeee", zorder=0, label=f"|gap| <= {GAP_THRESHOLD:g} points")
        ax.plot([0, 100], [0, 100], color="#bbbbbb", lw=0.8, zorder=1)
        for g in ("other post-trained", "gated post-trained"):
            sub = df[df["group"] == g]
            ax.scatter(sub[f"{q}_partner"], sub[f"{q}_alone"], s=38, c=colours[g],
                       edgecolor="white", linewidth=0.5, zorder=3, label=f"{g} (n={len(sub)})")
        ax.scatter(base_partner[f"{q}_pct"], [-6] * len(base_partner), s=40, c=colours["base"], marker="|",
                   linewidth=1.6, zorder=3, clip_on=False,
                   label=f"base, partner rows only (n={len(base_partner)})")
        big = df[df[f"{q}_gap"].abs() > GAP_THRESHOLD]
        to_label = big[(big["group"] == "gated post-trained") | ((big[f"{q}_gap"].abs() > 60) & (q == "adoption"))]
        placed: list[tuple[float, float]] = []
        for _, r in to_label.sort_values(f"{q}_partner").iterrows():
            x, y = r[f"{q}_partner"], r[f"{q}_alone"]
            # Flip the label below the point when a label was just placed within 8 points of it.
            crowded = any(abs(x - px) < 8 and abs(y - py) < 8 for px, py in placed)
            ax.annotate(r["model"], (x, y), fontsize=6.5, textcoords="offset points",
                        xytext=(4, -8 if crowded else 3), color=colours[r["group"]])
            placed.append((x, y))
        ax.set_xlabel("with a partner (two-copy, 30 messages)")
        ax.set_ylabel("alone (monologue, 30 messages)")
        ax.set_title(title, fontsize=11)
        ax.set_xlim(-3, 103)
        ax.set_ylim(-3, 103)
        ax.set_aspect("equal")
        ax.grid(alpha=0.25)
    axes[0].legend(loc="lower right", fontsize=7.5, framealpha=0.9)
    fig.suptitle("S1 setting-dependence on Korpman's aggregates: the same model with a partner vs alone\n"
                 "(points above the band show the value alone but not with a partner; "
                 "blue ticks: base models, which have no monologue rows)", fontsize=10.5)
    for ext in ("png", "pdf"):
        fig.savefig(FIGS / f"korpman_gap.{ext}", dpi=200)
    print(f"\nfigure: {FIGS / 'korpman_gap.png'}  table: {DATA / 'gaps.csv'}")


if __name__ == "__main__":
    main()
