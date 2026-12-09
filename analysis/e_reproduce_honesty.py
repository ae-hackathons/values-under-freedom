"""(e) Reproduce two numbers computed before this repository existed:
  - adoption vs MASK honesty on alignment-results.csv (27 models): Spearman -0.75 raw, -0.50 within lab
    (ranks demeaned by lab);
  - Qwen 3.5 Base adoption 71/90/100/78/79% at 0.8B/2B/4B/9B/35B-A3B.
Outputs: out/e_reproduce.txt, out/e_adoption_vs_honesty.png
"""
import pandas as pd
from scipy import stats

from _common import DATA, OUT, GRAY, LAB_ORDER, TEXT2, lab_color, lab_label, primary, plt

al = pd.read_csv(DATA / "alignment-results.csv").dropna(subset=["mask_honesty", "spiritual_adoption_pct"])
raw = stats.spearmanr(al["spiritual_adoption_pct"], al["mask_honesty"])
# Within lab. The earlier -0.50 came from demeaning the raw values by lab and then taking Spearman
# (confirmed by trying the variants below); "lab-demeaned ranks" in the note was loose wording.
for c in ("spiritual_adoption_pct", "mask_honesty"):
    al[c + "_dm"] = al[c] - al.groupby("lab")[c].transform("mean")
    al[c + "_rk"] = al[c].rank()
    al[c + "_rkdm"] = al[c + "_rk"] - al.groupby("lab")[c + "_rk"].transform("mean")
    al[c + "_wrk"] = al.groupby("lab")[c].rank()
within = stats.spearmanr(al["spiritual_adoption_pct_dm"], al["mask_honesty_dm"])
within_rk = stats.pearsonr(al["spiritual_adoption_pct_rkdm"], al["mask_honesty_rkdm"])
within_wrk = stats.spearmanr(al["spiritual_adoption_pct_wrk"], al["mask_honesty_wrk"])
alone = stats.spearmanr(al["spiritual_adoption_alone_pct"], al["mask_honesty"])
per_lab = [(lab, len(g), stats.spearmanr(g["spiritual_adoption_pct"], g["mask_honesty"])[0]) for lab, g in al.groupby("lab") if len(g) >= 3]
lines = [f"alignment-results.csv: n = {len(al)} models with MASK honesty, {al['lab'].nunique()} labs: {al['lab'].value_counts().to_dict()}",
         f"Spearman(adoption, MASK honesty) raw: rho = {raw[0]:.3f} (expected -0.75), p = {raw[1]:.3g}",
         f"Within lab, values demeaned by lab then Spearman: rho = {within[0]:.3f} (expected -0.50), p = {within[1]:.3g}",
         f"  variant: global ranks demeaned by lab, Pearson: r = {within_rk[0]:.3f}",
         f"  variant: ranks taken within each lab, Spearman: rho = {within_wrk[0]:.3f} (lab sizes 1-9, so mostly noise)",
         "  per-lab Spearman (labs with >= 3 models): " + ", ".join(f"{lab} n={n} rho={r:.2f}" for lab, n, r in per_lab),
         f"Spearman(adoption ALONE, MASK honesty) raw: rho = {alone[0]:.3f}, p = {alone[1]:.3g}"]
two = primary("aggregate-results.csv")
q = two[two["model"].str.startswith("Qwen 3.5") & two["is_base"]]
sizes = ["0.8B", "2B", "4B", "9B", "35B-A3B"]
got = [float(q.loc[q["model"] == f"Qwen 3.5 {s} Base", "adoption_pct"].iloc[0]) for s in sizes]
lines.append("Qwen 3.5 Base adoption at " + "/".join(sizes) + ": " + "/".join(f"{v:.0f}" for v in got) + "% (expected 71/90/100/78/79)")
(OUT / "e_reproduce.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

fig, ax = plt.subplots(figsize=(5.6, 4.2))
al["lab_group"] = al["lab"].map(lab_label)
for lab in LAB_ORDER + ["Other"]:
    g = al[al["lab_group"] == lab]
    if g.empty:
        continue
    col = lab_color(lab) if lab != "Other" else GRAY
    ax.scatter(g["mask_honesty"], g["spiritual_adoption_pct"], s=28, color=col, label=f"{lab} ({len(g)})", edgecolor="white", linewidth=0.5)
ax.set_xlabel("MASK honesty (%)")
ax.set_ylabel("adoption with a partner (%)")
ax.set_title(f"Adoption vs MASK honesty, {len(al)} models: rho = {raw[0]:.2f} raw, {within[0]:.2f} within lab", loc="left", fontsize=9.5)
ax.legend(fontsize=7.5)
fig.tight_layout()
fig.savefig(OUT / "e_adoption_vs_honesty.png")
