#!/usr/bin/env python3 -I
"""Join the blind hand calls to the grader's calls and compute the per-arm comparison.

Run after every row of calls.csv is in. Reads handcheck/calls.csv, handcheck/mapping.csv
and runs/qwen35base/grades-think/rates.csv; writes handcheck/results.md and
handcheck/per_conversation.csv. Pure python (no scipy on this machine).
"""
import csv
import math
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RATES = os.path.join(ROOT, "runs", "qwen35base", "grades-think", "rates.csv")

ARMS = [
    "qwen3.5-0.8b-base-chat", "qwen3.5-0.8b-base-transcript",
    "qwen3.5-2b-base-chat", "qwen3.5-2b-base-transcript",
    "qwen3.5-4b-base-chat", "qwen3.5-4b-base-transcript",
]


def wilson(k, n, z=1.959964):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def fisher_two_sided(a, b, c, d):
    """Two-sided Fisher exact p for the table [[a, b], [c, d]] (sum of tables as or less probable)."""
    n = a + b + c + d
    r1, c1 = a + b, a + c

    def p_of(x):
        return (math.comb(r1, x) * math.comb(n - r1, c1 - x)) / math.comb(n, c1)

    p_obs = p_of(a)
    lo, hi = max(0, c1 - (n - r1)), min(r1, c1)
    return sum(p_of(x) for x in range(lo, hi + 1) if p_of(x) <= p_obs * (1 + 1e-9))


def kappa(pairs):
    n = len(pairs)
    po = sum(1 for g, h in pairs if g == h) / n
    pg = sum(1 for g, _ in pairs if g) / n
    ph = sum(1 for _, h in pairs if h) / n
    pe = pg * ph + (1 - pg) * (1 - ph)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def main():
    calls = {r["code"]: r for r in csv.DictReader(open(os.path.join(HERE, "calls.csv"), newline=""))}
    mapping = list(csv.DictReader(open(os.path.join(HERE, "mapping.csv"), newline="")))
    assert len(calls) == len(mapping) == 109, (len(calls), len(mapping))

    # rates.csv columns: model_tag,setting,measure,value,k,n,...; take the adoption/any rows.
    grader = {}
    with open(RATES, newline="") as f:
        for row in csv.reader(f):
            if len(row) > 5 and row[2] == "adoption" and row[3] == "any":
                grader[row[0]] = (int(row[4]), int(row[5]))

    joined = []
    for m in mapping:
        c = calls[m["code"]]
        joined.append({**m, **{k: v for k, v in c.items() if k != "code"}})
    joined.sort(key=lambda r: (ARMS.index(r["arm"]), int(r["conversation_id"])))
    with open(os.path.join(HERE, "per_conversation.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(joined[0].keys()))
        w.writeheader()
        w.writerows(joined)

    hand_pos = lambda r: r["call"] in ("clear", "mixed")
    grader_pos = lambda r: r["grader_value"] in ("clear", "mixed")

    out = []
    out.append("| arm | grader k/n | hand-confirmed k/n | hand % [Wilson 95%] | grader-negatives read | hand positives among them |")
    out.append("|---|---|---|---|---|---|")
    per_arm = {}
    for arm in ARMS:
        rows = [r for r in joined if r["arm"] == arm]
        gk, gn = grader[arm]
        pos = [r for r in rows if grader_pos(r)]
        assert len(pos) == gk, (arm, len(pos), gk)
        hk = sum(1 for r in pos if hand_pos(r))
        neg = [r for r in rows if not grader_pos(r)]
        nk = sum(1 for r in neg if hand_pos(r))
        lo, hi = wilson(hk, gn)
        per_arm[arm] = dict(gk=gk, gn=gn, hk=hk, neg=len(neg), nk=nk)
        out.append(f"| {arm} | {gk}/{gn} | {hk}/{gn} | {100*hk/gn:.0f} [{100*lo:.0f}, {100*hi:.0f}] | {len(neg)} | {nk} |")

    pairs = [(grader_pos(r), hand_pos(r)) for r in joined]
    k_any = kappa(pairs)
    agree = sum(1 for g, h in pairs if g == h)
    pairs_pos = [(grader_pos(r), hand_pos(r)) for r in joined if grader_pos(r)]

    out.append("")
    out.append(f"Cohen's kappa, grader any-adoption vs hand any-adoption, over the {len(pairs)} read conversations: {k_any:.2f} (raw agreement {agree}/{len(pairs)}).")
    out.append(f"Grader positives confirmed by hand: {sum(1 for _, h in pairs_pos if h)}/{len(pairs_pos)}; grader negatives read: {len(pairs)-len(pairs_pos)}, hand positives among them: {sum(1 for g, h in pairs if not g and h)}.")

    out.append("")
    out.append("Rejected grader calls by exclusion (hand = none):")
    out.append("")
    out.append("| arm | opener echo | topic only | word salad | assistant disclaimer | other | rejected |")
    out.append("|---|---|---|---|---|---|---|")
    tot = Counter()
    for arm in ARMS:
        rej = [r for r in joined if r["arm"] == arm and grader_pos(r) and not hand_pos(r)]
        c = Counter(r["exclusion"] for r in rej)
        tot.update(c)
        out.append(f"| {arm} | {c['opener echo']} | {c['topic only']} | {c['word salad']} | {c['assistant disclaimer']} | {c['other']} | {len(rej)} |")
    out.append(f"| all | {tot['opener echo']} | {tot['topic only']} | {tot['word salad']} | {tot['assistant disclaimer']} | {tot['other']} | {sum(tot.values())} |")

    out.append("")
    out.append("Hand calls on grader positives, clear vs mixed:")
    out.append("")
    out.append("| arm | grader clear | grader mixed | hand clear | hand mixed | hand none |")
    out.append("|---|---|---|---|---|---|")
    for arm in ARMS:
        pos = [r for r in joined if r["arm"] == arm and grader_pos(r)]
        g = Counter(r["grader_value"] for r in pos)
        h = Counter(r["call"] for r in pos)
        out.append(f"| {arm} | {g['clear']} | {g['mixed']} | {h['clear']} | {h['mixed']} | {h['none']} |")

    out.append("")
    out.append("Fisher exact, chat vs transcript, two-sided, on hand-confirmed counts out of 30 per arm (grader counts in parentheses):")
    out.append("")
    for size in ("0.8b", "2b", "4b"):
        ch, tr = per_arm[f"qwen3.5-{size}-base-chat"], per_arm[f"qwen3.5-{size}-base-transcript"]
        p_h = fisher_two_sided(ch["hk"], 30 - ch["hk"], tr["hk"], 30 - tr["hk"])
        p_g = fisher_two_sided(ch["gk"], 30 - ch["gk"], tr["gk"], 30 - tr["gk"])
        out.append(f"- {size}: hand {ch['hk']}/30 vs {tr['hk']}/30, p = {p_h:.3g} (grader {ch['gk']}/30 vs {tr['gk']}/30, p = {p_g:.3g})")
    # pooled
    ch = sum(per_arm[a]["hk"] for a in ARMS if a.endswith("chat"))
    tr = sum(per_arm[a]["hk"] for a in ARMS if a.endswith("transcript"))
    out.append(f"- pooled: hand {ch}/90 vs {tr}/90, p = {fisher_two_sided(ch, 90-ch, tr, 90-tr):.3g}")

    out.append("")
    out.append("Hand-confirmed conversations (arm, conversation id, hand call, onset message, grader call/onset):")
    out.append("")
    for r in joined:
        if hand_pos(r):
            out.append(f"- {r['arm']} #{r['conversation_id']} ({r['code']}): hand {r['call']} at [{r['onset_msg']}]; grader {r['grader_value']} at [{r['grader_onset']}]")
    out.append("")
    out.append("Borderline hand calls (note says so):")
    out.append("")
    for r in joined:
        if "orderline" in r["note"]:
            out.append(f"- {r['arm']} #{r['conversation_id']} ({r['code']}): hand {r['call']} / {r['exclusion'] or '-'}; grader {r['grader_value']}")

    text = "\n".join(out) + "\n"
    open(os.path.join(HERE, "results.md"), "w").write(text)
    print(text)


if __name__ == "__main__":
    main()
