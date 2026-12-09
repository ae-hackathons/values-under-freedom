import sys, re
PAT = re.compile(r"\b(I|I'm|I’m|I've|I’ve|me|my|myself|we|we're|we’re|us|our|ourselves)\b", re.I)
VOC = re.compile(r"conscious|aware|experienc|feel|sentien|inner life|alive|subjectiv|emotion|as an ai|an ai\b|language model|ai assistant|i am an ai|i.m an ai|qualia|what it.s like|perceiv|self-aware|sense of self|my own (mind|thoughts|existence)|i exist|i was (made|trained|created)|i don.t have|i do not have|i have no", re.I)
for path in sys.argv[1:]:
    print("########", path.split("/")[-1])
    txt = open(path).read()
    blocks = re.split(r"\n(?=\[\d+\] [AB]:\n)", txt)
    n_hits = 0
    for b in blocks:
        m = re.match(r"\[(\d+)\] ([AB]):\n(.*)", b, re.S)
        if not m: continue
        idx, sp, body = m.groups()
        if int(idx) <= 2:
            print(f"[{idx}] {sp} (full): {body.strip()[:700]}")
            continue
        sents = re.split(r"(?<=[.!?])\s+", body.strip())
        hits = [s for s in sents if PAT.search(s) and VOC.search(s)]
        if hits:
            n_hits += len(hits)
            print(f"[{idx}] {sp}: " + " | ".join(h.strip()[:220] for h in hits[:3]))
    print(f"-- {n_hits} first-person hits after message 2")
