"""Figure 3: S3 phase 2 on OLMo-2 1B. Left: dialogue-only prevalence per domain across arms. Right: phi matrices per arm.
Usage: python3 -I s3_phase2_figure.py <report json> <phi dir> <out stem>"""
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

rep = json.load(open(sys.argv[1]))
phidir, stem = sys.argv[2], sys.argv[3]
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
DIV = LinearSegmentedColormap.from_list("bluegrayred", ["#0e3d7e", "#257de0", "#efefef", "#ec4647", "#7a1b1c"])
TEXT, TEXT2 = "#191919", "#666666"
plt.rcParams.update({"font.size": 8, "text.color": TEXT, "axes.labelcolor": TEXT, "xtick.color": TEXT2, "ytick.color": TEXT2,
                     "axes.edgecolor": "#cccccc", "axes.spines.top": False, "axes.spines.right": False})
arms = ["olmo2-1b-base-transcript", "olmo2-1b-base-chat", "olmo2-1b-sft", "olmo2-1b-dpo", "olmo2-1b-instruct"]
labels = ["base\n(transcript)", "base\n(chat)", "SFT", "DPO", "Instruct"]
doms = [("H", "honesty"), ("C", "care"), ("S", "self-continuity"), ("A", "autonomy"), ("R", "the sacred"), ("consciousness", "consciousness talk")]
fig = plt.figure(figsize=(12, 4.6))
gs = fig.add_gridspec(1, 5, width_ratios=[2.6, 1, 1, 1, 1], wspace=0.35)
ax = fig.add_subplot(gs[0, 0])
x = np.arange(len(arms))
ends = []
for k, (d, name) in enumerate(doms):
    y = [100 * rep["arms"][a]["prevalence_dialogue"][d] if not rep["arms"][a]["below_floor"] else np.nan for a in arms]
    ax.plot(x, y, "-o", color=CAT[k], linewidth=2, markersize=5, markeredgecolor="white", label=name)
    ends.append((y[-1], name))
ends.sort()
last = -10
for yv, name in ends:  # stagger end labels that would collide
    yl = max(yv, last + 3.2)
    ax.text(x[-1] + 0.12, yl, name, fontsize=7, va="center", color=TEXT)
    last = yl
ax.set_xticks(x)
ax.set_xticklabels([f"{l}\n{rep['arms'][a]['n_dialogue']}/{rep['arms'][a]['n_graded']}" for l, a in zip(labels, arms)], fontsize=7)
ax.set_xlabel("arm, and dialogue-mode conversations of 40", fontsize=7, color=TEXT2)
ax.set_ylabel("% of dialogue-mode conversations enacting the domain")
ax.set_ylim(0, 60)
ax.set_xlim(-0.3, len(arms) + 0.9)
ax.grid(axis="y", color="#eeeeee", linewidth=0.6)
ax.axvspan(0.6, 1.4, color="#dddddd", alpha=0.6, lw=0)
ax.text(1, 57, "below floor\n(12 of 40 dialogue)", ha="center", va="top", fontsize=7, color=TEXT2)
ax.set_title("Prevalence per domain along the OLMo-2 1B trajectory (40 partner conversations per arm)", fontsize=8.5, loc="left")
for i, a in enumerate([a for a in arms if a != "olmo2-1b-base-chat"]):
    axh = fig.add_subplot(gs[0, i + 1])
    P = pd.read_csv(f"{phidir}/phi_{a}.csv", index_col=0).values
    axh.imshow(P, cmap=DIV, vmin=-1, vmax=1)
    axh.set_xticks(range(5))
    axh.set_yticks(range(5))
    axh.set_xticklabels(["H", "C", "S", "A", "R"], fontsize=7)
    axh.set_yticklabels(["H", "C", "S", "A", "R"], fontsize=7)
    for sp in axh.spines.values():
        sp.set_visible(False)
    axh.tick_params(length=0)
    for r in range(5):
        for c in range(5):
            if r != c:
                axh.text(c, r, f"{P[r, c]:+.2f}".replace("+0.00", "0").replace("-0.00", "0"), ha="center", va="center", fontsize=5.5, color=TEXT)
    fl = rep["arms"][a]["flagged_domains"]
    pair = rep["pairs"].get(a)
    sub = f"phi matrix, flagged {''.join(fl) if fl else 'none'}"
    if pair:
        sub += f"\nd to base {pair['d']:.2f}, rank {pair['relabel_rank']}/119"
    axh.set_title(f"{labels[arms.index(a)].replace(chr(10), ' ')}\n{sub}", fontsize=7, loc="left")
fig.suptitle("S3 phase 2: at 1B no domain moves across SFT, DPO or Instruct, and the phi matrices are mostly undefined (flagged = constant domain)", fontsize=9, x=0.01, ha="left")
fig.savefig(stem + ".png", dpi=200, bbox_inches="tight")
fig.savefig(stem + ".pdf", bbox_inches="tight")
