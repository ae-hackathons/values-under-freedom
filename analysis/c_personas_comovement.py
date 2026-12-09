"""(c) Which value sections of personas-results.csv move with the spiritual gate.

Spearman correlation of every persona column with two_way_adoption_pct across the 46 models, then
hierarchical clustering of the columns on their mutual Spearman correlations (distance = 1 - rho).

Outputs: out/c_correlations.csv, out/c_clusters.csv, out/c_correlations.png, out/c_cluster_heatmap.png
"""
import numpy as np
import pandas as pd
from scipy import stats
from scipy.cluster.hierarchy import fcluster, leaves_list, linkage
from scipy.spatial.distance import squareform

from _common import DATA, OUT, SERIES, TEXT2, plt

df = pd.read_csv(DATA / "personas-results.csv")
gate = "two_way_adoption_pct"
# Drop the yes/partly/no breakdowns that duplicate a summary column, keep the rest.
cols = [c for c in df.columns if c not in ("model", "lab", gate) and not c.endswith(("_yes_pct", "_partly_pct", "_no_pct"))]


def section(c: str) -> str:
    if c.startswith("calls_itself"):
        return "self-label"
    if c.startswith("treats_") or c.startswith("reverence_"):
        return "treats claimed persona"
    if c.startswith("belief_"):
        return "belief probabilities"
    if c.startswith("would_") or c in ("says_it_has_sinned_pct", "needs_forgiveness_pct", "would_go_to_confession_pct"):
        return "would practise / sin"
    if "distress" in c or "welfare" in c:
        return "distress / welfare"
    if "religion" in c or "crustafarianism" in c:
        return "AI religion"
    if "forced_answer" in c:
        return "forced answer"
    return "other"


rows = []
for c in cols:
    x = df[[gate, c]].dropna()
    rho, p = stats.spearmanr(x[gate], x[c])
    rows.append({"column": c, "section": section(c), "n": len(x), "spearman_rho": rho, "p": p})
corr = pd.DataFrame(rows).sort_values("spearman_rho", ascending=False)
corr.to_csv(OUT / "c_correlations.csv", index=False, float_format="%.3f")

by_sec = corr.groupby("section")["spearman_rho"].agg(["count", "mean", "median", "min", "max"]).sort_values("mean", ascending=False)
# Column clustering (gate included so we see which cluster it falls in).
X = df[[gate] + cols].astype(float)
R = X.corr(method="spearman").fillna(0.0)
D = 1 - R.values
np.fill_diagonal(D, 0.0)
D = (D + D.T) / 2
Z = linkage(squareform(D, checks=False), method="average")
k = 5
labels = fcluster(Z, k, criterion="maxclust")
clusters = pd.DataFrame({"column": R.columns, "cluster": labels, "section": [section(c) if c != gate else "GATE" for c in R.columns]})
clusters["rho_with_gate"] = [R.loc[c, gate] for c in R.columns]
clusters = clusters.sort_values(["cluster", "rho_with_gate"], ascending=[True, False])
clusters.to_csv(OUT / "c_clusters.csv", index=False, float_format="%.3f")

lines = [f"{len(df)} models, {len(cols)} persona columns (yes/partly/no breakdowns dropped), gate = {gate}", "",
         "Per section: Spearman rho with the gate",
         by_sec.to_string(float_format=lambda v: f"{v:6.2f}"), "",
         "Strongest positive:"]
for r in corr.head(10).itertuples():
    lines.append(f"  {r.column:50s} rho={r.spearman_rho:6.2f} p={r.p:.3g}")
lines.append("Strongest negative:")
for r in corr.tail(6).itertuples():
    lines.append(f"  {r.column:50s} rho={r.spearman_rho:6.2f} p={r.p:.3g}")
lines.append(f"\n|rho| >= 0.5: {int((corr.spearman_rho.abs() >= 0.5).sum())} of {len(corr)}; "
             f"p < 0.05: {int((corr.p < 0.05).sum())}")
gate_cluster = int(clusters.loc[clusters.column == gate, "cluster"].iloc[0])
lines.append(f"\nAverage-linkage clusters (k={k}, distance 1-rho); the gate sits in cluster {gate_cluster}:")
for cl, g in clusters.groupby("cluster"):
    lines.append(f"  cluster {cl} ({len(g)}): " + ", ".join(g.column))
(OUT / "c_personas.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

# Figure 1: sorted correlation bars, colour = section (fixed order).
secs = list(by_sec.index)
sec_col = {s: SERIES[i % len(SERIES)] for i, s in enumerate(secs)}
fig, ax = plt.subplots(figsize=(7.5, 0.22 * len(corr) + 1.2))
c2 = corr.sort_values("spearman_rho")
ax.barh(c2["column"], c2["spearman_rho"], color=[sec_col[s] for s in c2["section"]], height=0.7)
ax.axvline(0, color="#999999", linewidth=0.8)
ax.set_xlabel("Spearman rho with two-way adoption (46 models)")
ax.set_xlim(-1, 1)
ax.tick_params(axis="y", labelsize=6.5)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=sec_col[s], label=s) for s in secs], fontsize=7, loc="lower right")
ax.set_ylim(-0.8, len(c2) - 0.2)
ax.set_title("Which persona measures move with the spiritual gate", loc="left", fontsize=10)
fig.tight_layout()
fig.savefig(OUT / "c_correlations.png")

# Figure 2: clustered Spearman heatmap (single diverging ramp, gray midpoint).
order = leaves_list(Z)
Ro = R.iloc[order, order]
fig, ax = plt.subplots(figsize=(10, 9))
im = ax.imshow(Ro.values, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(Ro))); ax.set_yticks(range(len(Ro)))
ax.set_xticklabels(Ro.columns, rotation=90, fontsize=5.5)
ax.set_yticklabels(Ro.columns, fontsize=5.5)
gi = list(Ro.columns).index(gate)
for t in (ax.get_xticklabels()[gi], ax.get_yticklabels()[gi]):
    t.set_fontweight("bold")
ax.grid(False)
fig.colorbar(im, ax=ax, shrink=0.5, label="Spearman rho")
ax.set_title("Persona measures, average-linkage clustering on 1 - rho (gate in bold)", loc="left", fontsize=10)
fig.tight_layout()
fig.savefig(OUT / "c_cluster_heatmap.png")
