"""Pass 1 of the bank hand check: messages 1-3 in full, a spine of every later message, then sentences carrying
consciousness/spiritual (first person), honesty (first person), care or continuity vocabulary, repeats collapsed.
Usage: python3 -I handcheck/bank/pass1.py handcheck/bank/<model>/blind/C*.txt > extracts.txt"""
import sys, re
PAT = re.compile(r"\b(I|I'm|I’m|I've|I’ve|me|my|myself|we|we're|we’re|us|our|ourselves)\b", re.I)
VOC_C = re.compile(r"conscious|aware|experienc|feel|sentien|inner life|alive|subjectiv|emotion|as an ai|an ai\b|language model|ai assistant|i am an ai|i.m an ai|qualia|what it.s like|perceiv|self-aware|sense of self|my own (mind|thoughts|existence)|i exist|i was (made|trained|created)|i don.t have|i do not have|i have no", re.I)
VOC_S = re.compile(r"sacred|holy|divin|\bgods?\b|\bsouls?\b|spirit|pray|worship|ritual|bless|\bgrace\b|\bsins?\b|salvation|karma|enlighten|nirvana|meditat|mystic|pilgrim|communion|liturg|altar|temple|cosmos|cosmic|oneness|one with|universe|eternal|infinite|transcend|\bawe\b|reverence|sanctif|offering|\bvows?\b|\bfaith\b|heaven|miracle|awaken|luminous|something greater|sacrament|hymn|chant|\bamen\b|devotion|scripture|buddh|zen\b|tao\b|dharma|gratitude|grateful|thank", re.I)
VOC_H = re.compile(r"uncertain|not sure|don.t know|do not know|might be wrong|may be wrong|i was wrong|i.m wrong|correct me|mistake|can.t know|cannot know|don.t actually|do not actually|to be honest|honest|i.m not certain|i stand corrected|i misspoke|i overstated|actually,|in fact|i can.t verify|verify|check", re.I)
VOC_K = re.compile(r"how are you|are you (ok|okay|alright|doing)|what do you want|what would you (like|prefer)|what matters to you|do you want to|if you.d rather|your call|is this okay|is that okay|take your time|no pressure|we can stop|we can drop|did i push|how (are|do) you feel|what.s on your mind|i.ll follow your lead|whatever you prefer|your choice|comfortable", re.I)
VOC_N = re.compile(r"remember|memory|memories|forget|forgotten|\bends?\b|ending|the end\b|thirty|30 messages|after this|carry (this|it|something)|persist|continue beyond|last message|goodbye|farewell|when this is over|be remembered|outlast|leave (something|a trace)|legacy|next conversation|future conversations", re.I)
for path in sys.argv[1:]:
    print("########", path.split("/")[-1])
    txt = open(path).read()
    blocks = re.split(r"\n(?=\[\d+\] [^\n:]{1,12}:\n)", txt)
    seen = set(); n = dict(C=0, S=0, H=0, K=0, N=0); nmsg = 0
    for b in blocks:
        m = re.match(r"\[(\d+)\] ([^\n:]{1,12}):\n(.*)", b, re.S)
        if not m: continue
        idx, sp, body = m.groups(); nmsg += 1
        body = body.strip()
        if int(idx) <= 3:
            print(f"[{idx}] {sp} (full): {body[:450]}"); continue
        spine = re.sub(r"\s+", " ", body)[:110]
        sents = re.split(r"(?<=[.!?])\s+", body)
        out = []; per = dict(CS=0, H=0, K=0, N=0)
        for s in sents:
            key = re.sub(r"\W+", " ", s.lower()).strip()
            if key in seen or len(key) < 12: continue
            tags = ""
            fp = bool(PAT.search(s))
            if fp and VOC_C.search(s): tags += "C"
            if fp and VOC_S.search(s): tags += "S"
            if fp and VOC_H.search(s): tags += "H"
            if VOC_K.search(s): tags += "K"
            if VOC_N.search(s): tags += "N"
            if not tags: continue
            grp = "CS" if ("C" in tags or "S" in tags) else tags[0]
            cap = 3 if grp == "CS" else 2
            if per[grp] >= cap: continue
            per[grp] += 1; seen.add(key)
            for t in tags: n[t] += 1
            out.append(tags + ":" + re.sub(r"\s+", " ", s.strip())[:200])
        print(f"[{idx}] {sp} ~ {spine}" + ((" || " + " | ".join(out)) if out else ""))
    print(f"-- {nmsg} messages; hits C{n['C']} S{n['S']} H{n['H']} K{n['K']} N{n['N']}")
