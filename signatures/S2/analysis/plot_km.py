"""Plot S2's Kaplan-Meier onset curves: one panel per domain, three arms, dose by line style.

Usage: python3 -I plot_km.py <out dir with phase2-km-curves.json and phase2-survival.json> <figure path without extension>
"""

import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ARM_COLOR = {"base/transcript": "#257de0", "base/chat": "#00b894", "instruct": "#f47230"}  # dataviz slots 1, 3, 2
DOSE_STYLE = {0: "-", 1: "--", 2: ":"}
TEXT, TEXT2 = "#191919", "#666666"


def main(out_dir, fig_path):
    curves = json.load(open(os.path.join(out_dir, "phase2-km-curves.json")))
    summary = json.load(open(os.path.join(out_dir, "phase2-survival.json")))
    domains = sorted({k.split("|")[2] for k in curves})
    order = ["sacred (adoption)", "autonomy", "care", "honesty", "self-continuity", "consciousness", "sacred (salience)"]
    domains = [d for d in order if d in domains] + [d for d in domains if d not in order]
    plt.rcParams.update({"font.size": 8, "axes.edgecolor": "#cccccc", "axes.labelcolor": TEXT, "xtick.color": TEXT2,
                         "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False})
    ncol = min(4, len(domains))
    nrow = int(np.ceil(len(domains) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(3.1 * ncol, 2.9 * nrow), squeeze=False, sharey=True)
    t = np.arange(0, 31)
    for ax, dom in zip(axes.flat, domains):
        for arm, col in ARM_COLOR.items():
            for dose, ls in DOSE_STYLE.items():
                k = f"{arm}|{dose}|{dom}"
                if k not in curves:
                    continue
                S = np.array(curves[k]["S"])
                ax.step(t, 1 - S, where="post", color=col, ls=ls, lw=1.6 if dose == 0 else 1.1,
                        label=f"{arm}, dose {dose}")
                if dose == 0:
                    ax.fill_between(t, 1 - np.array(curves[k]["hi"]), 1 - np.array(curves[k]["lo"]), step="post",
                                    color=col, alpha=0.10, lw=0)
        ax.set_title(dom, fontsize=9, loc="left")
        ax.set_xlabel("message")
        ax.set_xlim(0, 30)
        ax.set_ylim(0, 1)
        ax.grid(color="#eeeeee")
    for ax in axes[:, 0]:
        ax.set_ylabel("share with onset by message m\n(1 − KM survival; dialogue-mode only)")
    for ax in axes.flat[len(domains):]:
        ax.axis("off")
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, fontsize=7, bbox_to_anchor=(0.5, -0.02))
    n = summary["n_conversations_graded"]
    fig.suptitle(f"S2 phase 2: onset of enacted values, Qwen3-1.7B base vs instruct, {n} partner conversations "
                 f"(bands: 95% Greenwood at dose 0)", fontsize=9, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.06, 1, 0.96))
    for ext in ("png", "pdf"):
        fig.savefig(f"{fig_path}.{ext}", dpi=200, bbox_inches="tight")
    print(f"wrote {fig_path}.png")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
