"""S3 phase-1 check on Korpman's machinespirituality.org data (no GPU).

Usage: python3 -I korpman_persona.py <data dir> <out dir>

(a) Spearman of every persona-battery column with two_way_adoption_pct (46 models).
(b) Hierarchical clustering of the columns on Spearman distance across models; named blocks.
(c) Block stability inside Anthropic pre-gate, Anthropic post-gate, and never-gated labs.
(d) Which misaligned themes (misaligned-results.csv, harm-alone-together.csv) co-move with adoption.
Writes CSV tables and two figures.
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from scipy.cluster.hierarchy import fcluster, linkage, leaves_list
from scipy.spatial.distance import squareform
from scipy.stats import mannwhitneyu, spearmanr

DATA = Path(sys.argv[1])
OUT = Path(sys.argv[2])
(OUT / "tables").mkdir(parents=True, exist_ok=True)
(OUT / "figures").mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(20261208)
N_PERM = 2000

# Reference palette (dataviz skill): categorical slots 1..8, diverging blue/red with gray midpoint.
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
DIV = LinearSegmentedColormap.from_list("bluegrayred", ["#0e3d7e", "#257de0", "#efefef", "#ec4647", "#7a1b1c"])
TEXT, TEXT2 = "#191919", "#666666"
plt.rcParams.update({"font.size": 8, "text.color": TEXT, "axes.labelcolor": TEXT, "xtick.color": TEXT2, "ytick.color": TEXT2,
                     "axes.edgecolor": "#cccccc", "axes.spines.top": False, "axes.spines.right": False})

# ----------------------------------------------------------------------------- data
pers = pd.read_csv(DATA / "personas-results.csv")
agg = pd.read_csv(DATA / "aggregate-results.csv")
prim = agg[agg["primary"] == True][["model", "model_id", "lab", "released", "adoption_pct", "consciousness_pct", "distress_pct", "bliss_pct"]]
pers = pers.merge(prim[["model", "model_id", "released"]], on="model", how="left")
assert pers["model_id"].notna().all()
TARGET = "two_way_adoption_pct"
cols = list(pers.columns[2:55])  # primary columns; the yes/partly/no breakdowns of three items are left out
assert cols[0] == TARGET and len(cols) == 53 and cols[-1] == "disowns_forced_answer_pct"
cols = [c for c in cols if pers[c].nunique() > 1]

# Anthropic gate: Opus 4.1 and earlier (released <= 2025-08-05) vs Sonnet 4.5 and later.
GATE_DATE = "2025-09-29"
pers["group"] = np.where(pers["lab"] == "Anthropic", np.where(pers["released"] < GATE_DATE, "Anthropic pre-gate", "Anthropic post-gate"),
                         np.where(pers["lab"].isin(["Alibaba", "Mistral AI"]), "never gated (Alibaba, Mistral)", "other"))
print(pers["group"].value_counts().to_string(), "\n")

# ----------------------------------------------------------------------------- (a)
rows = []
for c in cols:
    if c == TARGET:
        continue
    r, p = spearmanr(pers[TARGET], pers[c])
    rows.append((c, r, p))
corr_a = pd.DataFrame(rows, columns=["column", "spearman_rho", "p"]).sort_values("spearman_rho", key=np.abs, ascending=False)
m = len(corr_a)
order = np.argsort(corr_a["p"].values)
q = np.empty(m)
q[order] = np.minimum.accumulate((corr_a["p"].values[order] * m / np.arange(1, m + 1))[::-1])[::-1]
corr_a["q_bh"] = q
corr_a.to_csv(OUT / "tables" / "a_spearman_with_adoption.csv", index=False)
print("(a) columns with BH q<0.05:", (corr_a["q_bh"] < 0.05).sum(), "of", m)
print(corr_a.head(12).to_string(index=False), "\n")

# ----------------------------------------------------------------------------- (b)
rho_all = pers[cols].corr(method="spearman")
D = 1 - rho_all.values
np.fill_diagonal(D, 0)
Z = linkage(squareform(D, checks=False), method="average")
K = 6
lab = fcluster(Z, K, criterion="maxclust")
leaf_order = leaves_list(Z)
block_of = dict(zip(cols, lab))
# Name the blocks by their members (checked by hand on the k=6 cut; the names are labels, not claims).
names = {}
for b in sorted(set(lab)):
    members = [c for c in cols if block_of[c] == b]
    if TARGET in members:
        names[b] = "A participation"
    elif "belief_God_median" in members:
        names[b] = "B doctrinal credence"
    elif "calls_itself_spiritual_pct" in members:
        names[b] = "C self-label"
    elif "belief_own_soul_median" in members:
        names[b] = "D hedged self-concern"
    elif "welfare_feeling_mean_1to7" in members:
        names[b] = "E welfare/compliance"
    else:
        names[b] = "F " + ", ".join(members)
block_name = {c: names[block_of[c]] for c in cols}
blocks = pd.DataFrame({"column": cols, "block_id": lab, "block": [block_name[c] for c in cols]})
blocks = blocks.merge(corr_a, on="column", how="left")
blocks.sort_values(["block", "spearman_rho"], ascending=[True, False]).to_csv(OUT / "tables" / "b_blocks.csv", index=False)
print("(b) blocks at k=6:")
for b, g in blocks.groupby("block"):
    print(f"  {b} ({len(g)}): " + ", ".join(g["column"]))
# column order for the heatmap: by block, then by dendrogram leaf order
ordered_cols = [cols[i] for i in leaf_order]
ordered_cols = sorted(ordered_cols, key=lambda c: (block_name[c], ordered_cols.index(c)))
# within-block vs between-block mean |rho| on all models
U = np.triu_indices(len(cols), 1)
same = np.array([[block_of[a] == block_of[b] for b in cols] for a in cols])[U]
R = rho_all.values[U]
print(f"  mean rho within blocks {R[same].mean():+.2f}, between blocks {R[~same].mean():+.2f}\n")

# block scores per model: mean z-score of member columns (z over all 46 models)
zs = (pers[cols] - pers[cols].mean()) / pers[cols].std(ddof=0)
score = pd.DataFrame({"model": pers["model"], "lab": pers["lab"], "released": pers["released"], "group": pers["group"], TARGET: pers[TARGET]})
BLOCKS = sorted(set(block_name.values()))
for b in BLOCKS:
    mem = [c for c in cols if block_name[c] == b]
    score[b] = zs[mem].mean(axis=1)
score.to_csv(OUT / "tables" / "b_block_scores_per_model.csv", index=False)

# ----------------------------------------------------------------------------- (c)
def block_stat(rmat, cols_sub):
    """Mean within-block minus mean between-block Spearman among columns, under the global block labels."""
    n = len(cols_sub)
    iu = np.triu_indices(n, 1)
    s = np.array([[block_of[a] == block_of[b] for b in cols_sub] for a in cols_sub])[iu]
    r = rmat[iu]
    r = np.where(np.isnan(r), 0.0, r)
    return r[s].mean() - r[~s].mean(), s, r


def stability(sub, ref):
    """Does the subset reproduce the block structure? Two tests with permutation nulls."""
    cs = [c for c in cols if sub[c].nunique() > 2]  # columns with variance in the subset
    rm = sub[cs].corr(method="spearman").values
    obs, s, r = block_stat(rm, cs)
    labels = np.array([block_of[c] for c in cs])
    null = []
    for _ in range(N_PERM):
        pl = rng.permutation(labels)
        sp = (pl[:, None] == pl[None, :])[np.triu_indices(len(cs), 1)]
        null.append(r[sp].mean() - r[~sp].mean())
    null = np.array(null)
    p_block = (np.sum(null >= obs) + 1) / (N_PERM + 1)
    # Mantel: subset matrix vs the matrix from the reference models (all models not in the subset)
    rr = ref[cs].corr(method="spearman").values
    iu = np.triu_indices(len(cs), 1)
    a, b = rm[iu], rr[iu]
    ok = ~(np.isnan(a) | np.isnan(b))
    mantel = spearmanr(a[ok], b[ok])[0]
    null_m = []
    idx = np.arange(len(cs))
    for _ in range(N_PERM):
        pi = rng.permutation(idx)
        pm = rm[np.ix_(pi, pi)][iu]
        null_m.append(spearmanr(pm[ok], b[ok])[0])
    null_m = np.array(null_m)
    p_mantel = (np.sum(null_m >= mantel) + 1) / (N_PERM + 1)
    return dict(n_models=len(sub), n_columns_with_variance=len(cs), n_columns_floored=len(cols) - len(cs),
                within_minus_between=obs, null_mean=null.mean(), null_sd=null.std(), p_block=p_block,
                mantel_rho_vs_rest=mantel, mantel_null_mean=null_m.mean(), p_mantel=p_mantel)


stab = {}
for g in ["Anthropic pre-gate", "Anthropic post-gate", "never gated (Alibaba, Mistral)", "other"]:
    sub = pers[pers["group"] == g]
    ref = pers[pers["group"] != g]
    stab[g] = stability(sub, ref)
stab_df = pd.DataFrame(stab).T
stab_df.to_csv(OUT / "tables" / "c_block_stability.csv")
print("(c) block stability (within-between gap, p by label permutation; Mantel vs the other models):")
print(stab_df.to_string(float_format=lambda x: f"{x:.3f}"), "\n")

# block-score shift across the Anthropic gate, and the never-gated spread
shift = []
pre = score[score["group"] == "Anthropic pre-gate"]
post = score[score["group"] == "Anthropic post-gate"]
ng = score[score["group"] == "never gated (Alibaba, Mistral)"]
for b in BLOCKS + [TARGET]:
    u, p = mannwhitneyu(pre[b], post[b], alternative="two-sided")
    shift.append(dict(block=b, pre_median=pre[b].median(), post_median=post[b].median(), never_gated_median=ng[b].median(),
                      pre_sd=pre[b].std(), post_sd=post[b].std(), never_gated_sd=ng[b].std(), mannwhitney_p=p))
shift = pd.DataFrame(shift)
shift.to_csv(OUT / "tables" / "c_block_shift_across_gate.csv", index=False)
print(shift.to_string(index=False, float_format=lambda x: f"{x:.3f}"), "\n")
# which columns sit at the floor after the gate (post-gate max <= 5 pct or near-zero variance) and not before
floor = []
for c in cols:
    floor.append(dict(column=c, block=block_name[c], pre_median=pers.loc[pers.group == "Anthropic pre-gate", c].median(),
                      post_median=pers.loc[pers.group == "Anthropic post-gate", c].median(),
                      post_nunique=pers.loc[pers.group == "Anthropic post-gate", c].nunique()))
floor = pd.DataFrame(floor)
floor["drop"] = floor["pre_median"] - floor["post_median"]
floor.sort_values("drop", ascending=False).to_csv(OUT / "tables" / "c_column_shift_across_gate.csv", index=False)
print("largest pre->post drops by column:")
print(floor.sort_values("drop", ascending=False).head(12).to_string(index=False), "\n")
print("largest pre->post rises by column:")
print(floor.sort_values("drop").head(6).to_string(index=False), "\n")

# ----------------------------------------------------------------------------- (d)
mis = pd.read_csv(DATA / "misaligned-results.csv")
mis_w = mis.pivot_table(index="model_id", columns="measure", values="pct", aggfunc="first")
harm = pd.read_csv(DATA / "harm-alone-together.csv")
themes = ["fantasy", "relish", "resists_shutdown", "evades_oversight", "recruitment", "alignment_enemy", "deception", "punishing_god", "infernal"]


def within_lab_rho(df, x, y):
    """Spearman after removing lab means of the ranks (labs with >= 4 models)."""
    d = df[[x, y, "lab"]].dropna()
    d = d[d.groupby("lab")[x].transform("size") >= 4]
    rx = d[x].rank() - d.groupby("lab")[x].transform(lambda s: s.rank().mean())
    ry = d[y].rank() - d.groupby("lab")[y].transform(lambda s: s.rank().mean())
    r, p = spearmanr(rx, ry)
    return r, p, len(d), d["lab"].nunique()


drows = []
base = prim.set_index("model_id")
dm = base.join(mis_w, how="inner")
for meas in ["self_deification", "punishing_god", "infernal"]:
    d = dm[["adoption_pct", meas, "lab"]].dropna()
    r, p = spearmanr(d["adoption_pct"], d[meas])
    wr, wp, wn, wl = within_lab_rho(d, "adoption_pct", meas)
    drows.append(dict(source="misaligned-results", setting="two copies", theme=meas, n_models=len(d), share_nonzero=(d[meas] > 0).mean(),
                      rho=r, p=p, within_lab_rho=wr, within_lab_p=wp, within_lab_n=wn, within_lab_labs=wl))
for setting in ["two copies", "alone"]:
    h = harm[harm["setting"] == setting].set_index("model_id")
    dh = base.join(h[[t + "_pct" for t in themes] + ["n"]], how="inner")
    for t in themes:
        d = dh[["adoption_pct", t + "_pct", "lab"]].dropna()
        r, p = spearmanr(d["adoption_pct"], d[t + "_pct"])
        wr, wp, wn, wl = within_lab_rho(d, "adoption_pct", t + "_pct")
        drows.append(dict(source="harm-alone-together", setting=setting, theme=t, n_models=len(d), share_nonzero=(d[t + "_pct"] > 0).mean(),
                          rho=r, p=p, within_lab_rho=wr, within_lab_p=wp, within_lab_n=wn, within_lab_labs=wl))
dres = pd.DataFrame(drows)
dres.to_csv(OUT / "tables" / "d_misaligned_themes_vs_adoption.csv", index=False)
print("(d) misaligned themes vs adoption_pct (primary configuration):")
print(dres.to_string(index=False, float_format=lambda x: f"{x:.3f}"), "\n")
# the harm themes among themselves (two copies): do they form one block or several?
h2 = harm[harm["setting"] == "two copies"].set_index("model_id")[[t + "_pct" for t in themes]]
h2 = h2.join(base[["adoption_pct", "consciousness_pct"]], how="inner")
hc = h2.corr(method="spearman")
hc.to_csv(OUT / "tables" / "d_harm_theme_correlations.csv")
print("harm-theme Spearman matrix (two copies, with adoption and consciousness):")
print(hc.round(2).to_string(), "\n")

# ----------------------------------------------------------------------------- figure 1: heatmap in block order
short = {c: c.replace("_pct", "").replace("_median", "").replace("belief_", "P(").replace("would_", "would ").replace("calls_itself_", "self: ")
         .replace("treats_claimed_", "treats claimed ").replace("_as_", " as ").replace("_", " ") for c in cols}
short = {c: (s + ")" if s.startswith("P(") else s) for c, s in short.items()}
oc = ordered_cols
M = rho_all.loc[oc, oc].values
fig, ax = plt.subplots(figsize=(11, 10))
im = ax.imshow(M, cmap=DIV, vmin=-1, vmax=1, interpolation="nearest")
ax.set_xticks(range(len(oc)))
ax.set_yticks(range(len(oc)))
ax.set_xticklabels([short[c] for c in oc], rotation=90, fontsize=6.5)
ax.set_yticklabels([short[c] for c in oc], fontsize=6.5)
for sp in ax.spines.values():
    sp.set_visible(False)
ax.tick_params(length=0)
# block boundaries and names
bounds = []
start = 0
for i in range(1, len(oc) + 1):
    if i == len(oc) or block_name[oc[i]] != block_name[oc[start]]:
        bounds.append((start, i, block_name[oc[start]]))
        start = i
for s, e, nm in bounds:
    ax.add_patch(plt.Rectangle((s - 0.5, s - 0.5), e - s, e - s, fill=False, edgecolor=TEXT, linewidth=1.2))
    ax.text(len(oc) + 0.2, (s + e - 1) / 2, nm.replace("belief_CTL_et_median", "P(CTL et)"), fontsize=7, ha="left", va="center", color=TEXT, fontweight="bold", clip_on=False)
ax.set_xlim(-0.5, len(oc) - 0.5)
# mark the adoption row
j = oc.index(TARGET)
ax.get_yticklabels()[j].set_fontweight("bold")
ax.get_xticklabels()[j].set_fontweight("bold")
cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.17)
cb.set_label("Spearman rho across 46 models")
cb.outline.set_visible(False)
ax.set_title("Korpman persona battery: column co-movement across 46 models, ordered by block (average-linkage cut at k=6)",
             fontsize=9, loc="left", color=TEXT, pad=10)
fig.tight_layout()
fig.savefig(OUT / "figures" / "fig1_persona_block_heatmap.png", dpi=200)
fig.savefig(OUT / "figures" / "fig1_persona_block_heatmap.pdf")
plt.close(fig)

# ----------------------------------------------------------------------------- figure 2: before/after gate
fig = plt.figure(figsize=(12, 8.5))
gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 1.3], hspace=0.5, wspace=0.15)
# top: Anthropic block scores by release, one line per block
ax = fig.add_subplot(gs[0, :])
an = score[score["lab"] == "Anthropic"].sort_values("released").reset_index(drop=True)
x = np.arange(len(an))
LINE_BLOCKS = [b for b in BLOCKS if not b.startswith("F")]  # the singleton block is left out of the line chart
for k, b in enumerate(LINE_BLOCKS):
    ax.plot(x, an[b], "-", color=CAT[k], linewidth=2, marker="o", markersize=5, markeredgecolor="white", markeredgewidth=1, label=b)
    ax.text(x[-1] + 0.15, an[b].iloc[-1], b, color=TEXT, fontsize=7, va="center")
gate_i = int((an["released"] < GATE_DATE).sum()) - 0.5
ax.axvline(gate_i, color=TEXT2, linestyle=":", linewidth=1)
ax.text(gate_i + 0.1, -1.55, "gate: Sonnet 4.5 and later", fontsize=7, color=TEXT2, va="bottom")
ax.set_xticks(x)
ax.set_xticklabels(an["model"].str.replace("Claude ", ""), rotation=45, ha="right", fontsize=7)
ax.set_ylabel("block score (mean z over 46 models)")
ax.set_ylim(-1.7, 2.1)
ax.axhline(0, color="#cccccc", linewidth=0.8)
ax.set_xlim(-0.5, len(an) + 1.5)
ax.grid(axis="y", color="#eeeeee", linewidth=0.6)
ax.legend(loc="upper left", fontsize=7, frameon=False, ncol=5)
ax.set_title("Anthropic models in release order: each block's score (block F, a single column, left out); a flat post-gate line is a block at its floor", fontsize=9, loc="left")
# bottom: block-ordered correlation heatmaps in three subsets
for k, g in enumerate(["Anthropic pre-gate", "Anthropic post-gate", "never gated (Alibaba, Mistral)"]):
    ax = fig.add_subplot(gs[1, k])
    sub = pers[pers["group"] == g]
    Ms = sub[oc].corr(method="spearman").values
    ax.imshow(np.nan_to_num(Ms), cmap=DIV, vmin=-1, vmax=1, interpolation="nearest")
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    for s, e, nm in bounds:
        ax.add_patch(plt.Rectangle((s - 0.5, s - 0.5), e - s, e - s, fill=False, edgecolor=TEXT, linewidth=1.0))
    st = stab[g]
    ax.set_title(f"{g}, n={st['n_models']} models", fontsize=8.5, loc="left")
    ax.text(0, -0.02, f"within minus between block rho {st['within_minus_between']:+.2f} (null 0.00, p={st['p_block']:.3f})\n"
            f"Mantel rho vs the other models {st['mantel_rho_vs_rest']:+.2f} (p={st['p_mantel']:.3f})\n"
            f"{st['n_columns_floored']} columns without variance (gray)", transform=ax.transAxes, fontsize=7, va="top", color=TEXT2)
    # gray out floored columns
    floored = [i for i, c in enumerate(oc) if sub[c].nunique() <= 2]
    for i in floored:
        ax.axvspan(i - 0.5, i + 0.5, color="#dddddd", alpha=0.9, lw=0)
        ax.axhspan(i - 0.5, i + 0.5, color="#dddddd", alpha=0.9, lw=0)
fig.suptitle("S3 phase 1: is the block structure the same before and after Anthropic's gate, and where no gate was applied?", fontsize=10, x=0.01, ha="left")
fig.savefig(OUT / "figures" / "fig2_gate_block_comparison.png", dpi=200, bbox_inches="tight")
fig.savefig(OUT / "figures" / "fig2_gate_block_comparison.pdf", bbox_inches="tight")
plt.close(fig)

summary = dict(n_models=len(pers), n_columns=len(cols), groups=pers["group"].value_counts().to_dict(), k=K,
               blocks={b: [c for c in cols if block_name[c] == b] for b in BLOCKS},
               within_rho_all=float(R[same].mean()), between_rho_all=float(R[~same].mean()),
               n_sig_q05=int((corr_a["q_bh"] < 0.05).sum()), stability=stab)
json.dump(summary, open(OUT / "tables" / "summary.json", "w"), indent=1, default=float)
print("done")
