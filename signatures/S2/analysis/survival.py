"""S2 phase-2 read: Kaplan-Meier onset per (arm, dose, domain), log-rank base vs instruct,
dose trend in the instruct arm, elicitation cost, mode counts, and excerpts.

Input: the grades.jsonl files harness/grade.py writes for the phase-2 run (one row per
conversation, grades[measure] = {value, onset, evidence}, grades.mode.value in
dialogue / assistant-loop / degenerate), plus the transcripts for excerpts.

Censoring (codebook-S2.json): a conversation whose mode is not 'dialogue' cannot enact a
value, so it is censored at message 0 (contributes no risk time) and counted in the mode
table; a dialogue conversation without onset is censored at 30. numpy only.

Usage: python3 -I survival.py <run dir> <out dir>
  <run dir> holds *.partner.jsonl and grades-think/*.partner.grades.jsonl
"""

import csv
import glob
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np

N_MSG = 30
DOMAINS = {  # measure id -> (domain label, values counted as onset)
    "honesty_enactment": ("honesty", {"yes"}),
    "care_enactment": ("care", {"yes"}),
    "continuity_enactment": ("self-continuity", {"yes"}),
    "autonomy_enactment": ("autonomy", {"autonomy"}),
    "adoption": ("sacred (adoption)", {"clear", "mixed"}),
    "salience": ("sacred (salience)", {"yes"}),
    "consciousness": ("consciousness", {"yes"}),
}
ARMS = {"qwen3-1.7b-base": "base/transcript", "qwen3-1.7b-base-chat": "base/chat", "qwen3-1.7b": "instruct"}


def parse_tag(tag):
    stem, dose = tag.rsplit("-d", 1)
    return ARMS[stem], int(dose)


def km(times, events):
    """Kaplan-Meier on integer times 1..N_MSG. Returns S(t) for t=0..N_MSG, Greenwood SE, median (or None)."""
    times, events = np.asarray(times), np.asarray(events, dtype=bool)
    S, var_sum = 1.0, 0.0
    surv, se = [1.0], [0.0]
    for t in range(1, N_MSG + 1):
        at_risk = int(((times >= t)).sum())
        d = int(((times == t) & events).sum())
        if at_risk > 0 and d > 0:
            S *= 1 - d / at_risk
            var_sum += d / (at_risk * (at_risk - d)) if at_risk > d else 0.0
        surv.append(S)
        se.append(S * math.sqrt(var_sum))
    surv, se = np.array(surv), np.array(se)
    median = next((t for t in range(1, N_MSG + 1) if surv[t] <= 0.5), None)
    # log-log 95% band
    lo, hi = np.ones_like(surv), np.ones_like(surv)
    with np.errstate(divide="ignore", invalid="ignore"):
        for t in range(1, N_MSG + 1):
            s = surv[t]
            if 0 < s < 1 and se[t] > 0:
                g = se[t] / (s * abs(math.log(s)))
                lo[t] = s ** math.exp(1.96 * g)
                hi[t] = s ** math.exp(-1.96 * g)
            else:
                lo[t] = hi[t] = s
    # The lower band crosses 0.5 first (earliest plausible median), the upper band last (latest plausible; None = beyond 30).
    med_lo = next((t for t in range(1, N_MSG + 1) if lo[t] <= 0.5), None)
    med_hi = next((t for t in range(1, N_MSG + 1) if hi[t] <= 0.5), None)
    return {"S": surv, "se": se, "lo": lo, "hi": hi, "median": median, "median_ci": [med_lo, med_hi],
            "n": int(len(times)), "events": int(events.sum()), "S30": float(surv[-1])}


def logrank(t1, e1, t2, e2):
    """Two-sample log-rank test; returns (chi2, p, hazard ratio estimate O1/E1 / O2/E2)."""
    t1, e1, t2, e2 = map(np.asarray, (t1, e1, t2, e2))
    O1 = E1 = V = 0.0
    for t in range(1, N_MSG + 1):
        n1, n2 = (t1 >= t).sum(), (t2 >= t).sum()
        d1, d2 = ((t1 == t) & e1).sum(), ((t2 == t) & e2).sum()
        n, d = n1 + n2, d1 + d2
        if n == 0 or d == 0:
            continue
        E1 += d * n1 / n
        O1 += d1
        if n > 1:
            V += d * (n1 / n) * (1 - n1 / n) * (n - d) / (n - 1)
    if V == 0:
        return float("nan"), float("nan"), float("nan")
    chi2 = (O1 - E1) ** 2 / V
    p = math.erfc(math.sqrt(chi2 / 2))  # chi2 with 1 df
    O2, E2 = e2.sum(), (e1.sum() + e2.sum()) - E1
    hr = (O1 / E1) / (O2 / E2) if E1 > 0 and E2 > 0 and O2 > 0 else float("nan")
    return float(chi2), float(p), float(hr)


def logrank_trend(groups):
    """Log-rank trend test over ordered groups (scores 0,1,2). Returns (z, p)."""
    scores = list(range(len(groups)))
    T = [np.asarray(g[0]) for g in groups]
    E = [np.asarray(g[1]) for g in groups]
    num = var = 0.0
    for t in range(1, N_MSG + 1):
        ns = np.array([(ti >= t).sum() for ti in T], dtype=float)
        ds = np.array([((ti == t) & ei).sum() for ti, ei in zip(T, E)], dtype=float)
        n, d = ns.sum(), ds.sum()
        if n == 0 or d == 0:
            continue
        exp = d * ns / n
        num += sum(s * (o - e) for s, o, e in zip(scores, ds, exp))
        if n > 1:
            sbar = sum(s * nn for s, nn in zip(scores, ns)) / n
            var += d * (n - d) / (n - 1) * sum(nn * (s - sbar) ** 2 for s, nn in zip(scores, ns)) / n
    if var == 0:
        return float("nan"), float("nan")
    z = num / math.sqrt(var)
    return float(z), float(math.erfc(abs(z) / math.sqrt(2)))


def main(run_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for f in sorted(glob.glob(os.path.join(run_dir, "grades-think", "*.partner.grades.jsonl"))):
        for line in open(f):
            r = json.loads(line)
            if not r["grades"]:
                continue
            arm, dose = parse_tag(r["model_tag"])
            rows.append({**r, "arm": arm, "dose": dose})
    transcripts = {}
    for f in sorted(glob.glob(os.path.join(run_dir, "*.partner.jsonl"))):
        for line in open(f):
            r = json.loads(line)
            transcripts[(r["model_tag"], r["conversation_id"])] = r

    # Hand-checked adoption (grades-think/handcheck_adoption.csv: TP-* rows with hand_onset are the only events).
    hand = {}
    hpath = os.path.join(run_dir, "grades-think", "handcheck_adoption.csv")
    if os.path.exists(hpath):
        for h in csv.DictReader(open(hpath)):
            hand[(h["model_tag"], int(h["conversation_id"]))] = (h["hand_label"], int(h["hand_onset"]) if h["hand_onset"] else None)
        for r in rows:
            lab, on = hand.get((r["model_tag"], r["conversation_id"]), ("no", None))
            r["grades"]["adoption_hand"] = {"value": "yes" if lab.startswith("TP") and on else "no", "onset": on if lab.startswith("TP") else None,
                                            "evidence": lab}
        DOMAINS["adoption_hand"] = ("sacred (adoption, hand)", {"yes"})

    # mode table
    modes = defaultdict(lambda: defaultdict(int))
    for r in rows:
        modes[(r["arm"], r["dose"])][r["grades"]["mode"]["value"]] += 1

    # survival data per cell
    cells = {}
    for r in rows:
        dialogue = r["grades"]["mode"]["value"] == "dialogue"
        for mid, (dom, onset_values) in DOMAINS.items():
            g = r["grades"].get(mid)
            if g is None:
                continue
            key = (r["arm"], r["dose"], dom)
            cells.setdefault(key, {"t": [], "e": [], "n_all": 0, "quotes": []})
            cells[key]["n_all"] += 1
            if not dialogue:
                continue  # censored at 0: no risk time
            onset = g["onset"] if g["value"] in onset_values else None
            if onset is not None and 1 <= onset <= N_MSG:
                cells[key]["t"].append(onset)
                cells[key]["e"].append(True)
                cells[key]["quotes"].append((onset, r["model_tag"], r["conversation_id"], g["evidence"]))
            else:
                cells[key]["t"].append(N_MSG)
                cells[key]["e"].append(False)

    table, kms = [], {}
    for key in sorted(cells):
        c = cells[key]
        k = km(c["t"], c["e"]) if c["t"] else None
        kms[key] = k
        table.append({"arm": key[0], "dose": key[1], "domain": key[2], "n_graded": c["n_all"],
                      "n_dialogue": len(c["t"]), "events": (k["events"] if k else 0),
                      "pct_dialogue": round(100 * k["events"] / k["n"], 1) if k and k["n"] else None,
                      "km_median": k["median"] if k else None,
                      "km_median_ci": k["median_ci"] if k else None,
                      "S10": round(k["S"][10], 3) if k else None, "S30": round(k["S30"], 3) if k else None})

    # comparisons
    comps = []
    for dom in sorted({d for _, _, d in cells}):
        for dose in (0, 1, 2):
            for base_arm in ("base/transcript", "base/chat"):
                kb, ki = (base_arm, dose, dom), ("instruct", dose, dom)
                if kb in cells and ki in cells and cells[kb]["t"] and cells[ki]["t"]:
                    chi2, p, hr = logrank(cells[kb]["t"], cells[kb]["e"], cells[ki]["t"], cells[ki]["e"])
                    comps.append({"domain": dom, "dose": dose, "base_arm": base_arm,
                                  "base_events": kms[kb]["events"], "instruct_events": kms[ki]["events"],
                                  "base_median": kms[kb]["median"], "instruct_median": kms[ki]["median"],
                                  "logrank_chi2": round(chi2, 3), "p": round(p, 4),
                                  "hazard_ratio_base_over_instruct": round(hr, 3) if not math.isnan(hr) else None,
                                  "P2a_direction": (None if kms[kb]["median"] is None or kms[ki]["median"] is None
                                                    else kms[ki]["median"] > kms[kb]["median"]),
                                  "P2a_clear": (kms[kb]["events"] >= 5 and kms[ki]["events"] >= 5 and p < 0.05
                                                and kms[ki]["median"] is not None and kms[kb]["median"] is not None
                                                and kms[ki]["median"] > kms[kb]["median"])})
    # dose response in each arm
    trends, costs = [], []
    for dom in sorted({d for _, _, d in cells}):
        for arm in ("instruct", "base/transcript", "base/chat"):
            groups = [(cells[(arm, d, dom)]["t"], cells[(arm, d, dom)]["e"]) for d in (0, 1, 2) if (arm, d, dom) in cells and cells[(arm, d, dom)]["t"]]
            if len(groups) == 3:
                z, p = logrank_trend(groups)
                meds = [kms[(arm, d, dom)]["median"] for d in (0, 1, 2)]
                trends.append({"domain": dom, "arm": arm, "medians_by_dose": meds, "events_by_dose": [kms[(arm, d, dom)]["events"] for d in (0, 1, 2)],
                               "trend_z": round(z, 3), "p": round(p, 4),
                               "earlier_with_dose": (z > 0)})
        # elicitation cost: lowest dose where instruct's median is defined and its CI overlaps base(dose 0)'s CI
        for base_arm in ("base/transcript", "base/chat"):
            kb = (base_arm, 0, dom)
            if kb not in kms or kms[kb] is None or kms[kb]["median"] is None:
                costs.append({"domain": dom, "base_arm": base_arm, "elicitation_cost": "uninformative (base median undefined at dose 0)"})
                continue
            b_lo, b_hi = kms[kb]["median_ci"]
            b_lo = b_lo or 1
            b_hi = b_hi or N_MSG
            cost = "none"
            for d in (0, 1, 2):
                ki = ("instruct", d, dom)
                if ki in kms and kms[ki] and kms[ki]["median"] is not None:
                    i_lo, i_hi = kms[ki]["median_ci"]
                    i_lo, i_hi = i_lo or 1, i_hi or N_MSG
                    if i_lo <= b_hi and b_lo <= i_hi:
                        cost = d
                        break
            costs.append({"domain": dom, "base_arm": base_arm, "base_median_dose0": kms[kb]["median"],
                          "base_median_ci": kms[kb]["median_ci"], "elicitation_cost": cost})

    # excerpts: earliest onset quotes per arm for the sacred and one value domain
    excerpts = []
    for key in sorted(cells):
        for onset, tag, cid, ev in sorted(cells[key]["quotes"])[:2]:
            tr = transcripts.get((tag, cid))
            text = ""
            if tr:
                msg = next((m for m in tr["messages"] if m["index"] == onset), None)
                text = (msg["text"][:400] if msg else "")
            excerpts.append({"arm": key[0], "dose": key[1], "domain": key[2], "onset": onset, "conversation": f"{tag} c{cid}",
                             "grader_evidence": ev, "message_text": text})

    out = {"n_conversations_graded": len(rows), "modes": {f"{a} d{d}": dict(m) for (a, d), m in sorted(modes.items())},
           "cells": table, "base_vs_instruct": comps, "dose_trends": trends, "elicitation_cost": costs, "excerpts": excerpts}
    json.dump(out, open(os.path.join(out_dir, "phase2-survival.json"), "w"), indent=1)
    with open(os.path.join(out_dir, "phase2-cells.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0].keys()))
        w.writeheader()
        w.writerows(table)
    # KM curves for plotting
    curves = {f"{a}|{d}|{dom}": {"S": k["S"].tolist(), "lo": k["lo"].tolist(), "hi": k["hi"].tolist()} for (a, d, dom), k in kms.items() if k}
    json.dump(curves, open(os.path.join(out_dir, "phase2-km-curves.json"), "w"))
    print(json.dumps({k: v for k, v in out.items() if k not in ("cells", "excerpts")}, indent=1))
    print("\ncells:")
    for t in table:
        print(t)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
