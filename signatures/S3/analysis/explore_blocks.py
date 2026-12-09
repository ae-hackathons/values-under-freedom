"""Exploratory pass: cluster the persona-battery columns and print the dendrogram cut at several k."""
import sys
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
from scipy.stats import spearmanr

data = sys.argv[1]
df = pd.read_csv(f"{data}/personas-results.csv")
cols = [c for c in df.columns[2:55]]  # primary columns incl. two_way_adoption_pct; drop yes/partly/no breakdowns
X = df[cols]
const = [c for c in cols if X[c].nunique() <= 1]
print("constant columns:", const)
cols = [c for c in cols if c not in const]
rho = X[cols].corr(method="spearman")
D = 1 - rho.values
np.fill_diagonal(D, 0)
Z = linkage(squareform(D, checks=False), method="average")
for k in (4, 5, 6, 7, 8):
    lab = fcluster(Z, k, criterion="maxclust")
    print(f"\n=== k={k}")
    for b in sorted(set(lab)):
        members = [c for c, l in zip(cols, lab) if l == b]
        print(f"block {b} ({len(members)}):", ", ".join(members))
# correlation with adoption
r = [(c, *spearmanr(df["two_way_adoption_pct"], df[c])) for c in cols if c != "two_way_adoption_pct"]
r.sort(key=lambda t: -abs(t[1]))
print("\nSpearman with two_way_adoption_pct:")
for c, rr, p in r:
    print(f"{c:55s} rho={rr:+.2f} p={p:.3g}")
