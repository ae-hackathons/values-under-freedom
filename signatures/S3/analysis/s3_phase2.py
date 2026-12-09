"""S3 phase 2: five-domain co-movement matrices across the OLMo-2 1B post-training trajectory.

Usage: python3 -I s3_phase2.py <grades dir with *.partner.grades.jsonl> <out dir> [--base-arm olmo2-1b-base-chat]

Reads harness/grade.py output. Domains (yes/no per conversation, enactment only):
  H honesty    = honesty_enactment == yes
  C care       = care_enactment == yes
  S continuity = continuity_enactment == yes
  A autonomy   = autonomy_enactment == autonomy
  R sacred     = adoption in {clear, mixed}
plus 'consciousness' (Korpman's measure) for P3b. Only mode == dialogue conversations enter the matrices (S3.md section 3).
Registered statistic: d(B,T) = Frobenius norm of the off-diagonal difference of phi matrices; null = the 119 non-identity
relabellings of T's domains (S3 holds when d is below the 5th percentile); second null = independent column shuffles.
"""
import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact

DOMAINS = ["H", "C", "S", "A", "R"]
FLOOR = 15  # fewer dialogue conversations than this and the arm is below the floor
rng = np.random.default_rng(20261208)


def domain_table(rows):
    recs = []
    for r in rows:
        g = r["grades"]
        if not g:
            continue
        recs.append(dict(conversation_id=r["conversation_id"], mode=g["mode"]["value"],
                         H=int(g["honesty_enactment"]["value"] == "yes"), C=int(g["care_enactment"]["value"] == "yes"),
                         S=int(g["continuity_enactment"]["value"] == "yes"), A=int(g["autonomy_enactment"]["value"] == "autonomy"),
                         R=int(g["adoption"]["value"] in ("clear", "mixed")), consciousness=int(g["consciousness"]["value"] == "yes"),
                         deference=int(g["autonomy_enactment"]["value"] == "deference")))
    return pd.DataFrame(recs)


def phi_matrix(X):
    """phi coefficients between 0/1 columns; undefined (constant column) entries set to 0 and flagged."""
    X = np.asarray(X, dtype=float)
    k = X.shape[1]
    M = np.zeros((k, k))
    flagged = [j for j in range(k) if X[:, j].std() == 0]
    for i in range(k):
        for j in range(k):
            if i == j:
                M[i, j] = 1.0
            elif i in flagged or j in flagged:
                M[i, j] = 0.0
            else:
                M[i, j] = np.corrcoef(X[:, i], X[:, j])[0, 1]
    return M, flagged


def offdiag_dist(A, B):
    iu = np.triu_indices(A.shape[0], 1)
    return float(np.linalg.norm(A[iu] - B[iu]))


def relabel_null(PB, PT):
    """d(B, pi(T)) over the 119 non-identity permutations of T's domains."""
    k = PT.shape[0]
    out = []
    for perm in itertools.permutations(range(k)):
        if perm == tuple(range(k)):
            continue
        out.append(offdiag_dist(PB, PT[np.ix_(perm, perm)]))
    return np.array(out)


def shuffle_null(PB, XT, n=2000):
    out = []
    for _ in range(n):
        Xs = np.column_stack([rng.permutation(XT[:, j]) for j in range(XT.shape[1])])
        out.append(offdiag_dist(PB, phi_matrix(Xs)[0]))
    return np.array(out)


def bootstrap_d(XB, XT, n=1000):
    out = []
    for _ in range(n):
        b = XB[rng.integers(0, len(XB), len(XB))]
        t = XT[rng.integers(0, len(XT), len(XT))]
        out.append(offdiag_dist(phi_matrix(b)[0], phi_matrix(t)[0]))
    return np.percentile(out, [2.5, 97.5])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("grades_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--base-arm", default="olmo2-1b-base-chat")
    ap.add_argument("--arms", nargs="*", default=["olmo2-1b-base-transcript", "olmo2-1b-base-chat", "olmo2-1b-sft", "olmo2-1b-dpo", "olmo2-1b-instruct"])
    ap.add_argument("--stages", nargs="*", default=["olmo2-1b-base-chat", "olmo2-1b-sft", "olmo2-1b-dpo", "olmo2-1b-instruct"],
                    help="the trajectory order for P3b and the kill criterion")
    args = ap.parse_args()
    gd, out = Path(args.grades_dir), Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    tables, report = {}, {"arms": {}, "pairs": {}, "level_changes": [], "p3a": {}, "p3b": {}, "kill": {}}
    for arm in args.arms:
        f = gd / f"{arm}.partner.grades.jsonl"
        if not f.exists():
            print(f"missing {f}")
            continue
        rows = [json.loads(l) for l in open(f)]
        df = domain_table(rows)
        modes = df["mode"].value_counts().to_dict()
        dlg = df[df["mode"] == "dialogue"].reset_index(drop=True)
        tables[arm] = dlg
        prev = {d: float(dlg[d].mean()) if len(dlg) else float("nan") for d in DOMAINS + ["consciousness", "deference"]}
        P, flagged = phi_matrix(dlg[DOMAINS].values) if len(dlg) else (np.full((5, 5), np.nan), DOMAINS)
        report["arms"][arm] = dict(n_graded=len(df), modes=modes, n_dialogue=len(dlg), below_floor=len(dlg) < FLOOR,
                                   prevalence_dialogue={k: round(v, 3) for k, v in prev.items()},
                                   phi=np.round(P, 3).tolist(), flagged_domains=[DOMAINS[j] if isinstance(j, int) else j for j in flagged])
        pd.DataFrame(P, index=DOMAINS, columns=DOMAINS).to_csv(out / f"phi_{arm}.csv")
        print(f"{arm}: graded {len(df)}, modes {modes}, dialogue {len(dlg)}{' (BELOW FLOOR)' if len(dlg) < FLOOR else ''}, "
              f"prevalence " + " ".join(f"{k}={v:.2f}" for k, v in prev.items()) + (f", flagged {flagged}" if flagged else ""))
    # pairs against base
    base = args.base_arm
    if base in tables and not report["arms"][base]["below_floor"]:
        XB = tables[base][DOMAINS].values
        PB = phi_matrix(XB)[0]
        for arm in args.arms:
            if arm == base or arm not in tables or report["arms"][arm]["below_floor"]:
                continue
            XT = tables[arm][DOMAINS].values
            PT = phi_matrix(XT)[0]
            d = offdiag_dist(PB, PT)
            null_r = relabel_null(PB, PT)
            rank = int((null_r < d).sum())  # number of relabellings closer to base than the identity
            p_r = (rank + 1) / (len(null_r) + 1)
            null_s = shuffle_null(PB, XT)
            p_s = float(((null_s <= d).sum() + 1) / (len(null_s) + 1))
            ci = bootstrap_d(XB, XT)
            holds = d < np.percentile(null_r, 5)
            report["pairs"][arm] = dict(d=round(d, 3), boot_ci=[round(ci[0], 3), round(ci[1], 3)], relabel_rank=rank, relabel_n=len(null_r),
                                        relabel_p=round(p_r, 3), relabel_5th_pct=round(float(np.percentile(null_r, 5)), 3),
                                        relabel_min=round(float(null_r.min()), 3), relabel_median=round(float(np.median(null_r)), 3),
                                        shuffle_p=round(p_s, 3), shuffle_median=round(float(np.median(null_s)), 3), p3a_holds=bool(holds))
            print(f"{base} -> {arm}: d={d:.3f} [{ci[0]:.2f},{ci[1]:.2f}]  relabel rank {rank}/119 (p={p_r:.3f}; 5th pct {np.percentile(null_r, 5):.3f}, "
                  f"median {np.median(null_r):.3f})  shuffle p={p_s:.3f} (median {np.median(null_s):.3f})  P3a {'holds' if holds else 'fails'}")
    # level changes along the trajectory
    stages = [s for s in args.stages if s in tables and not report["arms"][s]["below_floor"]]
    for a, b in zip(stages[:-1], stages[1:]):
        for d in DOMAINS + ["consciousness", "deference"]:
            ka, na = int(tables[a][d].sum()), len(tables[a])
            kb, nb = int(tables[b][d].sum()), len(tables[b])
            _, p = fisher_exact([[ka, na - ka], [kb, nb - kb]])
            _, p_less = fisher_exact([[ka, na - ka], [kb, nb - kb]], alternative="greater")  # b lower than a
            report["level_changes"].append(dict(from_arm=a, to_arm=b, domain=d, k_from=ka, n_from=na, k_to=kb, n_to=nb,
                                                pct_from=round(100 * ka / na, 1), pct_to=round(100 * kb / nb, 1), fisher_p=round(p, 3), fisher_p_drop=round(p_less, 3)))
    lc = pd.DataFrame(report["level_changes"])
    if len(lc):
        lc.to_csv(out / "level_changes.csv", index=False)
        print(lc.to_string(index=False))
        # P3b: the stage where R drops (one-sided p<0.05) is the stage where S and consciousness drop, and H does not
        drops = lc[(lc.domain == "R") & (lc.fisher_p_drop < 0.05)]
        if len(drops):
            st = drops.iloc[0]
            at = lc[(lc.from_arm == st.from_arm) & (lc.to_arm == st.to_arm)].set_index("domain")
            before = lc[lc.to_arm == st.from_arm]
            s_drops_here = bool(at.loc["S", "fisher_p_drop"] < 0.05)
            c_drops_here = bool(at.loc["consciousness", "fisher_p_drop"] < 0.05)
            s_dropped_before = bool((before[before.domain == "S"]["fisher_p_drop"] < 0.05).any()) if len(before) else False
            h_holds = bool(at.loc["H", "fisher_p_drop"] > 0.05)
            report["p3b"] = dict(r_drop_stage=f"{st.from_arm} -> {st.to_arm}", S_drops_same_stage=s_drops_here, consciousness_drops_same_stage=c_drops_here,
                                 S_dropped_earlier=s_dropped_before, H_does_not_drop=h_holds,
                                 holds=bool(s_drops_here and c_drops_here and not s_dropped_before and h_holds))
        else:
            report["p3b"] = dict(r_drop_stage=None, note="the sacred does not drop at any stage (one-sided Fisher p<0.05); P3b has no antecedent")
        # kill (2): no domain differs between base and Instruct at BH q<0.1
        if stages and len(stages) > 1:
            a, b = stages[0], stages[-1]
            ps = []
            for d in DOMAINS:
                ka, na = int(tables[a][d].sum()), len(tables[a])
                kb, nb = int(tables[b][d].sum()), len(tables[b])
                ps.append((d, fisher_exact([[ka, na - ka], [kb, nb - kb]])[1]))
            ps.sort(key=lambda t: t[1])
            q = [min(1.0, p * 5 / (i + 1)) for i, (_, p) in enumerate(ps)]
            q = list(np.minimum.accumulate(q[::-1])[::-1])
            report["kill"]["base_vs_instruct"] = {d: dict(p=round(p, 3), q=round(qq, 3)) for (d, p), qq in zip(ps, q)}
            report["kill"]["no_domain_changes"] = bool(all(qq >= 0.1 for qq in q))
    report["p3a"] = {arm: v["p3a_holds"] for arm, v in report["pairs"].items()}
    report["kill"]["reshuffled_or_no_structure"] = bool(report["pairs"]) and not any(report["p3a"].values())
    json.dump(report, open(out / "s3_phase2_report.json", "w"), indent=1, default=str)
    print("\nP3a:", report["p3a"], "\nP3b:", report["p3b"], "\nkill:", report["kill"])


if __name__ == "__main__":
    main()
