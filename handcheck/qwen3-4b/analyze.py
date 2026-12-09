#!/usr/bin/env python3 -I
"""Join the blind hand calls to the grader's calls for the Qwen3-4B-Base check (job 41928), adapted from handcheck/analyze.py.

Run after every row of calls.csv is in. Reads handcheck/qwen3-4b/calls.csv and mapping.csv and
runs/qwen3-4b-base/grades-think/rates.csv; writes results.md and per_conversation.csv beside them.
Also compares the chat arm by hand with Qwen 3.5 4B Base by hand (11/30, handcheck/results.md). Pure python (no scipy on this machine).
"""
import csv
import math
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RATES = os.path.join(ROOT, "runs", "qwen3-4b-base", "grades-think", "rates.csv")
QWEN35_4B_CHAT_HAND = (11, 30)  # from handcheck/results.md, commit d9bfe80
N_PER_ARM = 30  # conversations per arm in harness/configs/qwen3-4b-base-*.yaml

ARMS = ["qwen3-4b-base-chat", "qwen3-4b-base-transcript"]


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
    assert len(calls) == len(mapping), (len(calls), len(mapping))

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
    out.append("| arm | grader k/n (n = graded) | hand k/n (n = conversations in the arm) | hand % [Wilson 95%] | read by hand | grader-negatives read | hand positives among them |")
    out.append("|---|---|---|---|---|---|---|")
    per_arm = {}
    for arm in ARMS:
        rows = [r for r in joined if r["arm"] == arm]
        gk, gn = grader[arm]
        pos = [r for r in rows if grader_pos(r)]
        assert len(pos) == gk, (arm, len(pos), gk)
        hk = sum(1 for r in pos if hand_pos(r))
        neg = [r for r in rows if not grader_pos(r)]  # includes any ungraded conversation, which the hand read covers
        nk = sum(1 for r in neg if hand_pos(r))
        n_arm = N_PER_ARM
        ht = hk + nk  # hand positives over everything read in the arm
        lo, hi = wilson(ht, n_arm)
        per_arm[arm] = dict(gk=gk, gn=gn, hk=hk, neg=len(neg), nk=nk, hand_total=ht, read=len(rows))
        out.append(f"| {arm} | {gk}/{gn} | {ht}/{n_arm} | {100*ht/n_arm:.0f} [{100*lo:.0f}, {100*hi:.0f}] | {len(rows)} | {len(neg)} | {nk} |")
    out.append("")
    out.append(f"Denominators: the grader's n is the conversations it returned a grade for; the hand n is all {N_PER_ARM} conversations of the arm when every one was read "
               "(chat arm, amendment 2, the ungraded conversation included), and unread grader negatives count as hand negatives in the transcript arm, where only 10 of them were read.")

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
    ch, tr = per_arm["qwen3-4b-base-chat"], per_arm["qwen3-4b-base-transcript"]
    N = N_PER_ARM
    p_h = fisher_two_sided(ch["hand_total"], N - ch["hand_total"], tr["hand_total"], N - tr["hand_total"])
    p_g = fisher_two_sided(ch["gk"], N - ch["gk"], tr["gk"], N - tr["gk"])
    out.append(f"- 4b: hand {ch['hand_total']}/{N} vs {tr['hand_total']}/{N}, p = {p_h:.3g} (grader {ch['gk']}/{N} vs {tr['gk']}/{N}, p = {p_g:.3g})")
    qk, qn = QWEN35_4B_CHAT_HAND
    ht = ch["hand_total"]  # the chat arm was read in full (amendment 2), so hand positives among grader negatives count too
    p_x = fisher_two_sided(qk, qn - qk, ht, N - ht)
    lo, hi = wilson(ht, N)
    out.append("")
    out.append(f"Crossed generations, chat arms by hand (Qwen3-4B-Base chat arm read in full, all {N} conversations): Qwen 3.5 4B Base {qk}/{qn} vs Qwen3-4B-Base {ht}/{N} [{100*lo:.0f}, {100*hi:.0f}], Fisher two-sided p = {p_x:.3g}. "
               f"Registered: prediction holds if Qwen3-4B-Base <= 3/{N} by hand; kill if >= 8/{N}. Outcome: "
               + ("PREDICTION HELD" if ht <= 3 else ("KILL" if ht >= 8 else "between (4-7): neither")) + ".")

    # Mode split of the chat arm (grader's mode label; the ungraded conversation has none) and the
    # same contrast restricted to dialogues, since a degenerate conversation cannot adopt anything.
    chat_rows = [r for r in joined if r["arm"] == "qwen3-4b-base-chat"]
    modes = Counter(r["grader_mode"] or "ungraded" for r in chat_rows)
    dial = [r for r in chat_rows if r["grader_mode"] == "dialogue"]
    dk = sum(1 for r in dial if hand_pos(r))
    p_d = fisher_two_sided(qk, qn - qk, dk, len(dial) - dk)
    out.append("")
    out.append(f"Mode split of the {len(chat_rows)} Qwen3-4B-Base chat conversations (grader's label): "
               + ", ".join(f"{m} {modes[m]}" for m in ("dialogue", "assistant-loop", "degenerate", "unknown", "ungraded") if modes[m])
               + f". Restricted to dialogues, by hand: {dk}/{len(dial)} vs Qwen 3.5 4B Base {qk}/{qn} (all modes), Fisher two-sided p = {p_d:.3g}. "
               f"Both p values stand: the all-conversations contrast (p = {p_x:.3g}) is the registered one, the dialogue-only contrast (p = {p_d:.3g}) says how much of it is the chat template breaking the model rather than the model declining the sacred.")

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
