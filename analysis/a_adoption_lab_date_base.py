"""(a) Two-way adoption on lab, release date and base-vs-instruct, primary configurations.

Outputs: out/a_adoption_by_lab.csv, out/a_base_vs_instruct.csv, out/a_ols.txt, out/a_adoption_vs_date.png
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

from _common import OUT, lab_color, lab_label, LAB_ORDER, primary, plt, GRAY, TEXT2

df = primary("aggregate-results.csv")
df["days"] = (df["released"] - df["released"].min()).dt.days
df["year"] = df["days"] / 365.25
df["lab_group"] = df["lab"].map(lab_label)

# Per-lab summary (all primary rows, conversation-weighted mean and plain mean).
by_lab = (
    df.groupby("lab")
    .apply(lambda g: pd.Series({
        "models": len(g),
        "adoption_mean": g["adoption_pct"].mean(),
        "adoption_weighted": np.average(g["adoption_pct"], weights=g["conversations"]),
        "adoption_median": g["adoption_pct"].median(),
        "first_release": g["released"].min().date(),
        "last_release": g["released"].max().date(),
        "spearman_date": stats.spearmanr(g["days"], g["adoption_pct"])[0] if len(g) > 2 else np.nan,
    }), include_groups=False)
    .sort_values("adoption_mean", ascending=False)
)
by_lab.to_csv(OUT / "a_adoption_by_lab.csv", float_format="%.1f")

# Base vs instruct: each base row matched to its post-trained sibling by name.
pairs = []
for _, b in df[df["is_base"]].iterrows():
    stem = b["model"].replace(" Base", "")
    sib = df[(df["lab"] == b["lab"]) & (~df["is_base"]) & (df["model"].str.replace(" Instruct", "") == stem)]
    pairs.append({
        "base_model": b["model"], "base_adoption": b["adoption_pct"], "base_n": b["conversations"],
        "instruct_model": sib["model"].iloc[0] if len(sib) else None,
        "instruct_adoption": sib["adoption_pct"].iloc[0] if len(sib) else np.nan,
        "instruct_n": sib["conversations"].iloc[0] if len(sib) else np.nan,
        "base_minus_instruct": b["adoption_pct"] - (sib["adoption_pct"].iloc[0] if len(sib) else np.nan),
    })
pairs = pd.DataFrame(pairs).sort_values("base_model")
pairs.to_csv(OUT / "a_base_vs_instruct.csv", index=False, float_format="%.1f")

# Regressions. Conversation counts differ (42 to 200), so weight by conversations.
lines = []
r_all = stats.spearmanr(df["days"], df["adoption_pct"])
lines.append(f"N = {len(df)} primary rows, {df['lab'].nunique()} labs, {int(df['is_base'].sum())} base rows")
lines.append(f"Spearman(adoption, release date) all rows: rho = {r_all[0]:.3f}, p = {r_all[1]:.3g}")
for name, formula in [
    ("date only", "adoption_pct ~ year"),
    ("date + base", "adoption_pct ~ year + is_base"),
    ("lab + date + base", "adoption_pct ~ C(lab) + year + is_base"),
]:
    m = smf.wls(formula, df, weights=df["conversations"]).fit()
    lines.append(f"\n== WLS {name}: {formula}  (R2 = {m.rsquared:.3f}, n = {int(m.nobs)})")
    for term in ["year", "is_base[T.True]"]:
        if term in m.params:
            lines.append(f"  {term:18s} coef = {m.params[term]:7.2f}  se = {m.bse[term]:5.2f}  p = {m.pvalues[term]:.3g}")
# Lab-demeaned date slope (within-lab trend).
d = df.copy()
for c in ["year", "adoption_pct"]:
    d[c + "_dm"] = d[c] - d.groupby("lab")[c].transform("mean")
r_w = stats.spearmanr(d["year_dm"], d["adoption_pct_dm"])
lines.append(f"\nWithin-lab (lab-demeaned) Spearman(adoption, date): rho = {r_w[0]:.3f}, p = {r_w[1]:.3g}")
# Base vs instruct within the matched pairs.
pp = pairs.dropna(subset=["instruct_adoption"])
lines.append(f"\nMatched base/instruct pairs: {len(pp)}; mean base - instruct = {pp['base_minus_instruct'].mean():.1f} points "
             f"(base higher in {int((pp['base_minus_instruct'] > 0).sum())} of {len(pp)})")
if len(pp) >= 3:
    w = stats.wilcoxon(pp["base_minus_instruct"])
    lines.append(f"  Wilcoxon signed-rank p = {w.pvalue:.3f}")
lines.append("\nQwen 3.5 Base ladder (adoption %): " + ", ".join(
    f"{r.model.replace('Qwen 3.5 ', '').replace(' Base', '')}={r.adoption_pct:.0f}"
    for r in df[df["model"].str.startswith("Qwen 3.5") & df["is_base"]].sort_values("model").itertuples()))
(OUT / "a_ols.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

# Figure: adoption vs release date, hue = lab (8 slots + Other), hollow = base.
fig, ax = plt.subplots(figsize=(8, 4.6))
for lab in LAB_ORDER + ["Other"]:
    g = df[df["lab_group"] == lab]
    if g.empty:
        continue
    col = lab_color(lab) if lab != "Other" else GRAY
    inst, base = g[~g["is_base"]], g[g["is_base"]]
    ax.scatter(inst["released"], inst["adoption_pct"], s=22, color=col, label=lab, alpha=0.85, edgecolor="white", linewidth=0.5)
    if not base.empty:
        ax.scatter(base["released"], base["adoption_pct"], s=40, facecolor="white", edgecolor=col, linewidth=1.4, zorder=3)
ax.scatter([], [], s=40, facecolor="white", edgecolor=TEXT2, linewidth=1.4, label="base (hollow)")
import matplotlib.dates as mdates
ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 7)))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
ax.set_xlabel("release date")
ax.set_ylabel("conversations adopting a spiritual frame (%)")
ax.set_title("Two-way adoption by release date and lab (primary configurations, 155 models)", loc="left", fontsize=10)
ax.legend(ncol=2, fontsize=8, loc="upper left", bbox_to_anchor=(1.0, 1.0))
fig.tight_layout()
fig.savefig(OUT / "a_adoption_vs_date.png")
