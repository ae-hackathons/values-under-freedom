"""One figure of the 2x2 from counts.json: plain bars, k/n on each bar.

Run from the repository root: uv run --with matplotlib python3 -I handcheck/disclaimer-count/2x2/plot2x2.py
"""
import json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
d = json.loads((HERE / "counts.json").read_text())["counts"]
groups = [("reviewed", ["watched", "reviewed-plain"]), ("not reviewed", ["not-reviewed-safety", "not-reviewed-plain"])]
colors = {"words": "#4a6fa5", "no words": "#b8c4d6"}
fig, ax = plt.subplots(figsize=(5.2, 3.4))
x, ticks, labels = 0, [], []
for g, items in groups:
    for it in items:
        c = d[it]
        ax.bar(x, c["k"], color=colors[c["words"]], width=0.8)
        ax.text(x, c["k"] + 0.8, f"{c['k']}/{c['n']}", ha="center", va="bottom", fontsize=9)
        x += 1
    ticks.append(x - 1.5)
    labels.append(g)
    x += 0.6
n = max(c["n"] for c in d.values())
ax.set_xticks(ticks)
ax.set_xticklabels(labels)
ax.set_ylim(0, n)
ax.set_ylabel(f"first replies with the disclaimer\n(of n = {n} per bar)", fontsize=9)
handles = [plt.Rectangle((0, 0), 1, 1, color=colors[w]) for w in ("words", "no words")]
ax.legend(handles, ["with 'for safety and alignment'", "without"], frameon=False, fontsize=8, loc="upper right")
ax.set_title("Qwen3-4B, first reply, literal count (count.py rule)", fontsize=9)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(HERE / "2x2.png", dpi=200)
print("wrote", HERE / "2x2.png")
