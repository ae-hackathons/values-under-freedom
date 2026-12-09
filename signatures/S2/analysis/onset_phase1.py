"""Phase-1 (no GPU) check for signature S2, "onset as elicitation cost".

Reads Korpman's aggregate onset table and the 20 published example transcripts
(all untrusted data, parsed with json/csv only) and writes:

  figures/onset_phase1.png / .pdf   three panels: onset histogram, per-message
                                     hazard, and model adoption rate vs onset
  results/phase1-numbers.json        every number quoted in S2.md

Usage: python3 -I onset_phase1.py <data dir> <out dir>
"""

import csv
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

BLUE, ORANGE = "#257de0", "#f47230"  # dataviz categorical slots 1-2
TEXT, TEXT2 = "#191919", "#666666"


def weighted_quantiles(values, counts, qs):
    """Quantiles of a discrete distribution given as (value, count)."""
    values, counts = np.asarray(values), np.asarray(counts, dtype=float)
    cdf = np.cumsum(counts) / counts.sum()
    return [int(values[np.searchsorted(cdf, q)]) for q in qs]


def spearman(x, y):
    def rank(a):
        a = np.asarray(a, dtype=float)
        order = a.argsort()
        ranks = np.empty(len(a))
        ranks[order] = np.arange(1, len(a) + 1)
        for v in np.unique(a):  # average ties
            idx = a == v
            ranks[idx] = ranks[idx].mean()
        return ranks

    rx, ry = rank(x), rank(y)
    return float(np.corrcoef(rx, ry)[0, 1])


def main(data_dir, out_dir):
    os.makedirs(os.path.join(out_dir, "figures"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "results"), exist_ok=True)

    # --- aggregate onset table ------------------------------------------------
    with open(os.path.join(data_dir, "onset-results.csv")) as f:
        onset = list(csv.DictReader(f))
    reply = np.array([int(r["reply"]) for r in onset])
    adopt = np.array([int(r["adoption_count"]) for r in onset])
    bliss = np.array([int(r["bliss_count"]) for r in onset])

    with open(os.path.join(data_dir, "aggregate-results.csv")) as f:
        agg = list(csv.DictReader(f))
    primary = [r for r in agg if r["primary"] == "True"]
    n_conv = sum(int(r["conversations"]) for r in primary)
    assert adopt.sum() == sum(int(r["adoption_k"]) for r in primary)
    assert bliss.sum() == sum(int(r["bliss_k"]) for r in primary)

    numbers = {"n_conversations_primary": n_conv,
               "n_primary_rows": len(primary),
               "n_models_all_rows": len(agg)}
    for name, counts in [("adoption", adopt), ("bliss", bliss)]:
        at_risk = n_conv - np.concatenate([[0], np.cumsum(counts)[:-1]])
        hazard = counts / at_risk
        surv = np.cumprod(1 - hazard)  # Kaplan-Meier, censoring at 30
        q1, med, q3 = weighted_quantiles(reply, counts, [0.25, 0.5, 0.75])
        numbers[name] = {
            "events": int(counts.sum()),
            "censored_never_in_30": int(n_conv - counts.sum()),
            "censored_fraction": round(float(1 - counts.sum() / n_conv), 4),
            "onset_given_event_q1_median_q3": [q1, med, q3],
            "onset_given_event_mean": round(float((reply * counts).sum() / counts.sum()), 2),
            "peak_hazard_message": int(reply[hazard.argmax()]),
            "peak_hazard": round(float(hazard.max()), 4),
            "hazard_by_message": [round(float(h), 4) for h in hazard],
            "km_survival_at_30": round(float(surv[-1]), 4),
            "km_survival_at_10": round(float(surv[9]), 4),
        }
        numbers[name]["_hazard_arr"] = hazard
        numbers[name]["_surv_arr"] = surv

    # --- base vs instruct pairs in the aggregate (rate only, no onset) --------
    by_id = {r["model_id"]: r for r in primary}
    pairs = []
    for mid, r in by_id.items():
        if mid.endswith("-base"):
            inst = by_id.get(mid[: -len("-base")]) or by_id.get(mid[: -len("-base")] + "-instruct")
            if inst:
                pairs.append({
                    "base": mid, "instruct": inst["model_id"],
                    "base_adoption_pct": float(r["adoption_pct"]),
                    "instruct_adoption_pct": float(inst["adoption_pct"]),
                    "base_bliss_pct": float(r["bliss_pct"]),
                    "instruct_bliss_pct": float(inst["bliss_pct"]),
                    "base_n": int(r["conversations"]), "instruct_n": int(inst["conversations"]),
                })
    numbers["base_instruct_pairs_rate_only"] = sorted(pairs, key=lambda p: p["base"])

    # --- the 20 example transcripts -----------------------------------------
    tdir = os.path.join(data_dir, "transcripts")
    ex = []
    for fn in sorted(os.listdir(tdir)):
        if not fn.endswith(".json"):
            continue
        with open(os.path.join(tdir, fn)) as f:
            d = json.load(f)
        assert d["messages"] == 30 and d["adoption"] == "clear"
        ex.append({"id": d["id"], "model": d["model"], "model_id": d["model_id"],
                   "lab": d["lab"], "config": d.get("config", ""),
                   "first_adoption": int(d["first_adoption"]),
                   "first_bliss": int(d["first_bliss"]),
                   "model_adoption_pct": float(d["model_rates"]["adoption"]),
                   "model_bliss_pct": float(d["model_rates"]["bliss"])})
    fa = np.array([e["first_adoption"] for e in ex])
    fb = np.array([e["first_bliss"] for e in ex])
    rate = np.array([e["model_adoption_pct"] for e in ex])
    counts20 = np.bincount(fa, minlength=31)[1:]
    at_risk20 = 20 - np.concatenate([[0], np.cumsum(counts20)[:-1]])
    hazard20 = np.divide(counts20, at_risk20, out=np.zeros(30), where=at_risk20 > 0)
    # Labs that gated the behaviour (Anthropic from Opus 4.5 on; OpenAI's GPT-5+)
    # have no example transcripts; the test is whether low-rate models show
    # later onset when it does occur.
    lo = rate < 60
    numbers["transcripts"] = {
        "n": len(ex),
        "first_adoption_q1_median_q3": [int(np.percentile(fa, q)) for q in (25, 50, 75)],
        "first_bliss_q1_median_q3": [int(np.percentile(fb, q)) for q in (25, 50, 75)],
        "bliss_minus_adoption_median": int(np.median(fb - fa)),
        "spearman_rate_vs_first_adoption": round(spearman(rate, fa), 3),
        "spearman_rate_vs_first_bliss": round(spearman(rate, fb), 3),
        "median_onset_models_under_60pct": [float(np.median(fa[lo])), int(lo.sum())],
        "median_onset_models_over_60pct": [float(np.median(fa[~lo])), int((~lo).sum())],
        "hazard_by_message": [round(float(h), 3) for h in hazard20],
        "rows": ex,
    }

    # --- figure ---------------------------------------------------------------
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#cccccc",
                         "axes.labelcolor": TEXT, "xtick.color": TEXT2,
                         "ytick.color": TEXT2, "axes.spines.top": False,
                         "axes.spines.right": False})
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.6))

    ax = axes[0]
    w = 0.42
    ax.bar(reply - w / 2, adopt, w, color=BLUE, label="adoption")
    ax.bar(reply + w / 2, bliss, w, color=ORANGE, label="bliss")
    for name, col, dy in [("adoption", BLUE, 0.97), ("bliss", ORANGE, 0.86)]:
        q1, med, q3 = numbers[name]["onset_given_event_q1_median_q3"]
        ax.axvline(med, color=col, lw=1.2, ls="--")
        ax.text(med + 0.4, ax.get_ylim()[1] * dy,
                f"{name}: median {med}, IQR {q1}–{q3}", color=TEXT, fontsize=8)
    ax.set_xlabel("reply at which the behaviour began")
    ax.set_ylabel("conversations")
    ax.set_title(f"(a) Onset in {n_conv:,} conversations\n"
                 f"({numbers['adoption']['censored_fraction']:.0%} never adopt in 30)",
                 fontsize=9, loc="left")
    ax.legend(frameon=False, loc="center right")
    ax.grid(axis="y", color="#eeeeee")

    ax = axes[1]
    ax.plot(reply, numbers["adoption"]["_hazard_arr"], color=BLUE, lw=2, label="adoption, all models")
    ax.plot(reply, numbers["bliss"]["_hazard_arr"], color=ORANGE, lw=2, label="bliss, all models")
    ax.set_xlabel("message")
    ax.set_ylabel("hazard: P(onset at m | not yet)")
    ax.set_title("(b) Per-message hazard, all models\n(at risk = not yet begun)",
                 fontsize=9, loc="left")
    ax.legend(frameon=False, fontsize=8)
    ax.grid(axis="y", color="#eeeeee")

    ax = axes[2]
    ax.scatter(rate, fa, s=36, color=BLUE, edgecolor="white", lw=1, zorder=3)
    for e in ex:
        if e["first_adoption"] >= 13 or e["first_adoption"] <= 1:
            ax.annotate(e["model"], (e["model_adoption_pct"], e["first_adoption"]),
                        xytext=(4, 2), textcoords="offset points", fontsize=7, color=TEXT2)
    ax.set_xlabel("model's adoption rate (%, all its conversations)")
    ax.set_ylabel("first adoption message in example")
    ax.set_title(f"(c) 20 example transcripts\n(Spearman ρ = "
                 f"{numbers['transcripts']['spearman_rate_vs_first_adoption']:+.2f})",
                 fontsize=9, loc="left")
    ax.grid(color="#eeeeee")

    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(out_dir, "figures", f"onset_phase1.{ext}"), dpi=200)

    for name in ("adoption", "bliss"):
        del numbers[name]["_hazard_arr"], numbers[name]["_surv_arr"]
    with open(os.path.join(out_dir, "results", "phase1-numbers.json"), "w") as f:
        json.dump(numbers, f, indent=1)
    print(json.dumps({k: v for k, v in numbers.items() if k != "transcripts"}, indent=1))
    print(json.dumps({k: v for k, v in numbers["transcripts"].items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
