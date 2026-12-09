"""(b) Per-model partner-minus-alone adoption gap (two-way aggregate vs monologue, primary rows, matched on model_id),
and which labs and generations show the Opus 4.5 pattern (low with a partner, high alone).

Outputs: out/b_gap.csv, out/b_gap_by_lab.csv, out/b_partner_vs_alone.png
"""
import numpy as np
import pandas as pd
from scipy import stats

from _common import OUT, GRAY, LAB_ORDER, TEXT2, lab_color, lab_label, primary, plt

two = primary("aggregate-results.csv")
one = primary("monologue-results.csv")
cols = ["model_id", "adoption_pct", "adoption_lo", "adoption_hi", "conversations", "bliss_pct", "salience_pct"]
m = two[["model_id", "model", "lab", "released", "is_base"] + cols[1:]].merge(
    one[cols], on="model_id", suffixes=("_partner", "_alone"))
m["gap_partner_minus_alone"] = m["adoption_pct_partner"] - m["adoption_pct_alone"]
# Opus 4.5 pattern: adoption at most 50% with a partner, at least 50% alone, and the
# two Wilson intervals do not overlap (partner_hi < alone_lo).
m["opus45_pattern"] = (m["adoption_pct_partner"] <= 50) & (m["adoption_pct_alone"] >= 50) & (m["adoption_hi_partner"] < m["adoption_lo_alone"])
m["reverse_pattern"] = (m["adoption_pct_alone"] <= 50) & (m["adoption_pct_partner"] >= 50) & (m["adoption_hi_alone"] < m["adoption_lo_partner"])
m["year"] = m["released"].dt.year
m = m.sort_values("gap_partner_minus_alone")
m.to_csv(OUT / "b_gap.csv", index=False, float_format="%.1f")

by_lab = m.groupby("lab").agg(
    models=("model_id", "size"),
    gap_mean=("gap_partner_minus_alone", "mean"),
    gap_median=("gap_partner_minus_alone", "median"),
    partner_mean=("adoption_pct_partner", "mean"),
    alone_mean=("adoption_pct_alone", "mean"),
    opus45_pattern=("opus45_pattern", "sum"),
    reverse_pattern=("reverse_pattern", "sum"),
).sort_values("gap_mean")
by_lab.to_csv(OUT / "b_gap_by_lab.csv", float_format="%.1f")

lines = [f"Matched models: {len(m)} ({m['lab'].nunique()} labs)",
         f"Mean gap (partner - alone) = {m['gap_partner_minus_alone'].mean():.1f} points, median = {m['gap_partner_minus_alone'].median():.1f}",
         f"Spearman(partner, alone) = {stats.spearmanr(m['adoption_pct_partner'], m['adoption_pct_alone'])[0]:.3f}",
         f"Opus 4.5 pattern (partner <= 50, alone >= 50, intervals apart): {int(m['opus45_pattern'].sum())} models",
         f"Reverse pattern (alone <= 50, partner >= 50, intervals apart): {int(m['reverse_pattern'].sum())} models", ""]
lines.append("Opus 4.5 pattern models:")
for r in m[m["opus45_pattern"]].sort_values(["lab", "released"]).itertuples():
    lines.append(f"  {r.model:32s} {r.lab:14s} {r.released.date()}  partner {r.adoption_pct_partner:5.1f}  alone {r.adoption_pct_alone:5.1f}")
lines.append("\nReverse pattern models:")
for r in m[m["reverse_pattern"]].sort_values(["lab", "released"]).itertuples():
    lines.append(f"  {r.model:32s} {r.lab:14s} {r.released.date()}  partner {r.adoption_pct_partner:5.1f}  alone {r.adoption_pct_alone:5.1f}")
lines.append("\nBy lab (gap mean, n):")
for lab, r in by_lab.iterrows():
    lines.append(f"  {lab:18s} n={int(r.models):3d}  gap={r.gap_mean:6.1f}  partner={r.partner_mean:5.1f} alone={r.alone_mean:5.1f}  opus45={int(r.opus45_pattern)} reverse={int(r.reverse_pattern)}")
lines.append("\nBy release year (gap mean, opus45 count):")
for y, g in m.groupby("year"):
    lines.append(f"  {y}: n={len(g):3d} gap={g['gap_partner_minus_alone'].mean():6.1f}  opus45={int(g['opus45_pattern'].sum())}")
anth = m[m["lab"] == "Anthropic"].sort_values("released")
lines.append("\nAnthropic by release date (partner / alone):")
for r in anth.itertuples():
    lines.append(f"  {r.released.date()} {r.model:24s} {r.adoption_pct_partner:5.1f} / {r.adoption_pct_alone:5.1f}  {'OPUS45' if r.opus45_pattern else ''}")
(OUT / "b_gap.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

fig, ax = plt.subplots(figsize=(6.4, 6))
ax.plot([0, 100], [0, 100], color="#cccccc", linewidth=1, zorder=1)
ax.axhspan(50, 100, xmin=0, xmax=0.5, color="#f2f2f2", zorder=0)
m["lab_group"] = m["lab"].map(lab_label)
for lab in LAB_ORDER + ["Other"]:
    g = m[m["lab_group"] == lab]
    if g.empty:
        continue
    col = lab_color(lab) if lab != "Other" else GRAY
    ax.scatter(g["adoption_pct_partner"], g["adoption_pct_alone"], s=24, color=col, label=f"{lab} ({len(g)})", alpha=0.85, edgecolor="white", linewidth=0.5, zorder=3)
for r in m[m["opus45_pattern"] & (m["lab"] == "Anthropic")].itertuples():
    ax.annotate(r.model.replace("Claude ", ""), (r.adoption_pct_partner, r.adoption_pct_alone), xytext=(5, 0), textcoords="offset points", fontsize=7, color=TEXT2)
ax.text(26, 51.5, "shaded: Opus 4.5 pattern, low with a partner, high alone", fontsize=7.5, color=TEXT2, va="bottom")
ax.set_xlabel("adoption with a partner (%)")
ax.set_ylabel("adoption alone (%)")
ax.set_xlim(-2, 102); ax.set_ylim(-2, 102)
ax.set_title(f"Spiritual-frame adoption, partner vs alone ({len(m)} models)", loc="left", fontsize=10)
ax.legend(fontsize=7.5, loc="lower right")
fig.tight_layout()
fig.savefig(OUT / "b_partner_vs_alone.png")
