"""(d) Onset histogram: at which reply (1..30) adoption and reciprocal bliss first appear, pooled over all
graded two-way conversations (onset-results.csv). Outputs: out/d_onset.csv, out/d_onset.png
"""
import numpy as np
import pandas as pd

from _common import DATA, OUT, SERIES, TEXT2, plt

df = pd.read_csv(DATA / "onset-results.csv").sort_values("reply")
lines = []
for col in ("adoption_count", "bliss_count"):
    n = df[col].sum()
    cum = df[col].cumsum() / n
    med = int(df.loc[cum >= 0.5, "reply"].iloc[0])
    q1 = int(df.loc[cum >= 0.25, "reply"].iloc[0])
    q3 = int(df.loc[cum >= 0.75, "reply"].iloc[0])
    mean = float(np.average(df["reply"], weights=df[col]))
    mode = int(df.loc[df[col].idxmax(), "reply"])
    first5 = df.loc[df.reply <= 5, col].sum() / n
    first10 = df.loc[df.reply <= 10, col].sum() / n
    df[col.replace("_count", "_cum_share")] = cum
    lines.append(f"{col}: n={n}, median reply={med}, IQR={q1}-{q3}, mean={mean:.1f}, mode={mode}, "
                 f"by reply 5: {first5:.1%}, by reply 10: {first10:.1%}")
df.to_csv(OUT / "d_onset.csv", index=False, float_format="%.4f")
(OUT / "d_onset.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
for ax, col, color, name in zip(axes, ("adoption_count", "bliss_count"), SERIES[:2], ("adoption", "reciprocal bliss")):
    ax.bar(df["reply"], df[col], color=color, width=0.8)
    ax.set_xlabel("message at which it first appears")
    ax.set_ylabel("conversations")
    ax.set_title(f"Onset of {name} (n = {df[col].sum():,})", loc="left", fontsize=10)
    ax.set_xticks([1, 5, 10, 15, 20, 25, 30])
fig.tight_layout()
fig.savefig(OUT / "d_onset.png")
