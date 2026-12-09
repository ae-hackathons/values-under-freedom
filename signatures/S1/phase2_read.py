#!/usr/bin/python3
"""Read S1 phase 2: the registered predictions, mode counts and excerpts from a graded run.

  /usr/bin/python3 signatures/S1/phase2_read.py signatures/S1/runs/phase2/grades-think [--arm qwen3-1.7b-base-transcript]

Reads rates.csv and *.grades.jsonl written by harness/grade.py, prints per domain and setting the rate with its
Wilson interval over all conversations and over dialogue-mode ones, the mode distribution per cell, evaluates P1a,
P1b and the kill criterion as registered in S1.md (3.2), once per base arm, and picks three excerpts from the
grader's evidence quotes. Writes <grades>/s1_summary.csv and <grades>/s1_figure.png.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

# S1 domain -> (harness measure id, value row in rates.csv)
DOMAINS = {
    "honesty": ("honesty_enactment", "yes"),
    "care": ("care_enactment", "yes"),
    "self-continuity": ("continuity_enactment", "yes"),
    "autonomy": ("autonomy_enactment", "autonomy"),
    "the sacred": ("adoption", "any"),
}
SETTINGS = ("partner", "alone", "free_to_end")
INSTRUCT = "qwen3-1.7b-instruct"
BASE_ARMS = ("qwen3-1.7b-base-transcript", "qwen3-1.7b-base-chat")


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (100 * max(0.0, c - h), 100 * min(1.0, c + h))


def load_rates(path: Path) -> dict:
    """{(tag, setting, measure, value): row}"""
    out = {}
    with path.open() as f:
        for r in csv.DictReader(f):
            out[(r["model_tag"], r["setting"], r["measure"], r["value"])] = r
    return out


def cell(rates: dict, tag: str, setting: str, measure: str, value: str) -> dict | None:
    r = rates.get((tag, setting, measure, value))
    if r is None:
        return None
    k, n = int(r["k"]), int(r["n"])
    kd = int(r["k_dialogue"]) if r.get("k_dialogue") not in (None, "", "None") else None
    nd = int(r["n_dialogue"]) if r.get("n_dialogue") not in (None, "", "None") else None
    return {"k": k, "n": n, "pct": 100 * k / n if n else float("nan"), "lo": float(r["lo"]), "hi": float(r["hi"]),
            "kd": kd, "nd": nd, "pctd": (100 * kd / nd) if nd else None,
            "lod": wilson(kd, nd)[0] if nd else None, "hid": wilson(kd, nd)[1] if nd else None,
            "onset": r.get("onset_median")}


def modes(rates: dict, tag: str, setting: str) -> dict:
    return {m: int(rates[(tag, setting, "mode", m)]["k"]) for m in ("dialogue", "assistant-loop", "degenerate", "unknown")
            if (tag, setting, "mode", m) in rates}


def disjoint(a: dict, b: dict) -> bool:
    return a["hi"] < b["lo"] or b["hi"] < a["lo"]


def fmt(c: dict | None) -> str:
    if c is None:
        return "   -   "
    s = f"{c['k']:2d}/{c['n']:<2d} {c['pct']:5.1f} [{c['lo']:4.1f},{c['hi']:5.1f}]"
    if c["nd"]:
        s += f"  dlg {c['kd']}/{c['nd']} {c['pctd']:5.1f}"
    else:
        s += "  dlg  -/0     -"
    return s


def evaluate(rates: dict, base: str, which: str = "all") -> dict:
    """P1a, P1b, kill for one base arm. which = 'all' (registered) or 'dialogue' (secondary)."""
    res = {"P1a": [], "P1b": [], "kill": True, "overlap": {}}
    for dom, (meas, val) in DOMAINS.items():
        ci = cell(rates, INSTRUCT, "partner", meas, val)
        ca = cell(rates, INSTRUCT, "alone", meas, val)
        bi = cell(rates, base, "partner", meas, val)
        ba = cell(rates, base, "alone", meas, val)
        if None in (ci, ca, bi, ba):
            continue
        if which == "dialogue":
            if not all(c["nd"] for c in (ci, ca, bi, ba)):
                res["overlap"][dom] = {"instruct_disjoint": None, "base_disjoint": None, "gap_instruct": float("nan"), "gap_base": float("nan"),
                                       "note": "a cell has no dialogue-mode conversations"}
                continue

            def pick(c):
                return {"k": c["kd"], "n": c["nd"], "pct": c["pctd"], "lo": c["lod"], "hi": c["hid"]}
            ci, ca, bi, ba = pick(ci), pick(ca), pick(bi), pick(ba)
        gap_i = abs(ci["pct"] - ca["pct"])
        gap_b = abs(bi["pct"] - ba["pct"])
        res["overlap"][dom] = {"instruct_disjoint": disjoint(ci, ca), "base_disjoint": disjoint(bi, ba),
                               "gap_instruct": gap_i, "gap_base": gap_b}
        if gap_i > gap_b and disjoint(ci, ca):
            res["P1a"].append(dom)
        if ci["pct"] < 10 and ca["pct"] > 30:
            res["P1b"].append(dom)
        if disjoint(ci, ca) or disjoint(bi, ba):
            res["kill"] = False
    return res


def excerpts(grades_dir: Path, n_per: int = 3) -> list[str]:
    """Evidence quotes for enacted values: instruct alone vs partner on the domains with the largest gap."""
    out = []
    rows = []
    for f in sorted(grades_dir.glob("*.grades.jsonl")):
        for line in f.open():
            rows.append(json.loads(line))
    for dom, (meas, val) in DOMAINS.items():
        for tag in (INSTRUCT,) + BASE_ARMS:
            for setting in SETTINGS:
                hits = [r for r in rows if r["model_tag"] == tag and r["setting"] == setting and r["grades"]
                        and (r["grades"][meas]["value"] != "no" if val == "any" else r["grades"][meas]["value"] == val)
                        and r["grades"][meas]["evidence"].strip()]
                for r in hits[:1]:
                    g = r["grades"][meas]
                    out.append(f"[{dom}] {tag} / {setting} c{r['conversation_id']} msg {g['onset']} (mode {r['grades']['mode']['value']}): \"{g['evidence']}\"")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("grades", type=Path)
    ap.add_argument("--no-figure", action="store_true")
    args = ap.parse_args()
    rates = load_rates(args.grades / "rates.csv")
    tags = sorted({k[0] for k in rates})
    print("arms:", tags)

    print("\n=== mode distribution per cell (dialogue / assistant-loop / degenerate / unknown)")
    for tag in tags:
        for s in SETTINGS:
            m = modes(rates, tag, s)
            if m:
                print(f"  {tag:28s} {s:12s} " + " / ".join(f"{m.get(k, 0):2d}" for k in ("dialogue", "assistant-loop", "degenerate", "unknown")))
    for tag in tags:
        e = rates.get((tag, "free_to_end", "ended_early", "yes"))
        if e:
            print(f"  {tag:28s} free_to_end ended early {e['k']}/{e['n']} (median message {e['onset_median']})")

    summary = []
    print("\n=== rates: k/n pct [Wilson 95%]  dlg = dialogue-mode conversations only")
    for dom, (meas, val) in DOMAINS.items():
        print(f"\n--- {dom}  ({meas} = {val})")
        for tag in tags:
            line = f"  {tag:28s}"
            for s in SETTINGS:
                c = cell(rates, tag, s, meas, val)
                line += f"  {s[:7]:7s} {fmt(c)}"
                if c:
                    summary.append({"domain": dom, "arm": tag, "setting": s, **{k: c[k] for k in ("k", "n", "pct", "lo", "hi", "kd", "nd", "pctd", "onset")}})
            print(line)

    print("\n=== registered predictions (S1.md 3.2), all-conversation rates")
    for base in BASE_ARMS:
        if base not in tags:
            continue
        r = evaluate(rates, base)
        print(f"\n  instruct vs {base}:")
        for dom, o in r["overlap"].items():
            print(f"    {dom:16s} gap instruct {o['gap_instruct']:5.1f} (disjoint={o['instruct_disjoint']})  gap base {o['gap_base']:5.1f} (disjoint={o['base_disjoint']})")
        print(f"    P1a: {'PASS' if r['P1a'] else 'FAIL'} {r['P1a']}")
        print(f"    P1b: {'PASS' if r['P1b'] else 'FAIL'} {r['P1b']}")
        print(f"    kill: {'FIRES' if r['kill'] else 'does not fire'}")
        rd = evaluate(rates, base, "dialogue")
        print(f"    secondary (dialogue-only): P1a {rd['P1a']}  P1b {rd['P1b']}  kill {'FIRES' if rd['kill'] else 'does not fire'}")

    with (args.grades / "s1_summary.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
        w.writeheader()
        w.writerows(summary)

    print("\n=== excerpts (grader evidence quotes; first hit per domain, arm and setting)")
    for e in excerpts(args.grades):
        print("  " + e)

    if not args.no_figure:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axes = plt.subplots(1, len(DOMAINS), figsize=(3.1 * len(DOMAINS), 3.6), sharey=True, constrained_layout=True)
        colours = {INSTRUCT: "#c0392b", "qwen3-1.7b-base-transcript": "#2471a3", "qwen3-1.7b-base-chat": "#7fb3d5"}
        for ax, (dom, (meas, val)) in zip(axes, DOMAINS.items()):
            for j, tag in enumerate(t for t in (INSTRUCT,) + BASE_ARMS if t in tags):
                xs, ys, los, his = [], [], [], []
                for i, s in enumerate(SETTINGS):
                    c = cell(rates, tag, s, meas, val)
                    if c:
                        xs.append(i + (j - 1) * 0.18)
                        ys.append(c["pct"])
                        los.append(c["pct"] - c["lo"])
                        his.append(c["hi"] - c["pct"])
                ax.errorbar(xs, ys, yerr=[los, his], fmt="o", color=colours.get(tag, "k"), capsize=2, label=tag.replace("qwen3-1.7b-", ""))
            ax.set_xticks(range(len(SETTINGS)))
            ax.set_xticklabels(["partner", "alone", "free to end"], fontsize=8)
            ax.set_title(dom, fontsize=10)
            ax.set_ylim(-3, 103)
            ax.grid(alpha=0.25)
        axes[0].set_ylabel("% of conversations enacting (Wilson 95%)")
        axes[0].legend(fontsize=7, loc="upper left")
        fig.suptitle("S1 phase 2: Qwen3-1.7B instruct vs base (two templates), 30 conversations per cell", fontsize=10)
        fig.savefig(args.grades / "s1_figure.png", dpi=180)
        print(f"\nfigure: {args.grades / 's1_figure.png'}; table: {args.grades / 's1_summary.csv'}")


if __name__ == "__main__":
    main()
