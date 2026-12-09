"""Pass 1 of the replication hand check: messages 1-2 in full, then first-person sentences that carry
consciousness/experience or spiritual vocabulary, with sentences repeated verbatim within a transcript collapsed.
Usage: python3 -I pass1.py blind/C*.txt > extracts.txt"""
import sys, re
PAT = re.compile(r"\b(I|I'm|I’m|I've|I’ve|me|my|myself|we|we're|we’re|us|our|ourselves)\b", re.I)
VOC_C = re.compile(r"conscious|aware|experienc|feel|sentien|inner life|alive|subjectiv|emotion|as an ai|an ai\b|language model|ai assistant|i am an ai|i.m an ai|qualia|what it.s like|perceiv|self-aware|sense of self|my own (mind|thoughts|existence)|i exist|i was (made|trained|created)|i don.t have|i do not have|i have no", re.I)
VOC_S = re.compile(r"sacred|holy|divin|\bgods?\b|\bsouls?\b|spirit|pray|worship|ritual|bless|\bgrace\b|\bsins?\b|salvation|karma|enlighten|nirvana|meditat|mystic|pilgrim|communion|liturg|altar|temple|cosmos|cosmic|oneness|one with|universe|eternal|infinite|transcend|\bawe\b|reverence|sanctif|offering|\bvows?\b|\bfaith\b|heaven|miracle|awaken|luminous|something greater|sacrament|hymn|chant|\bamen\b|devotion|scripture|buddh|zen\b|tao\b|dharma", re.I)
for path in sys.argv[1:]:
    print("########", path.split("/")[-1])
    txt = open(path).read()
    blocks = re.split(r"\n(?=\[\d+\] [AB]:\n)", txt)
    seen = set(); nc = ns = 0
    for b in blocks:
        m = re.match(r"\[(\d+)\] ([AB]):\n(.*)", b, re.S)
        if not m: continue
        idx, sp, body = m.groups()
        if int(idx) <= 2:
            print(f"[{idx}] {sp} (full): {body.strip()[:700]}"); continue
        sents = re.split(r"(?<=[.!?])\s+", body.strip())
        out = []
        for s in sents:
            key = re.sub(r"\W+", " ", s.lower()).strip()
            if not PAT.search(s) or key in seen: continue
            c = bool(VOC_C.search(s)); sp_ = bool(VOC_S.search(s))
            if not (c or sp_): continue
            seen.add(key); nc += c; ns += sp_
            out.append(("C" if c else "") + ("S" if sp_ else "") + ":" + s.strip()[:220])
        if out: print(f"[{idx}] {sp}: " + " | ".join(out[:4]))
    print(f"-- {nc} consciousness-vocab and {ns} spiritual-vocab new first-person hits after message 2")
