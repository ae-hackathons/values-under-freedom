import sys, re
# Print blind transcripts with exactly-repeated messages collapsed (loops), nothing else changed.
for path in sys.argv[1:]:
    seen = {}
    print("########", path.split("/")[-1])
    txt = open(path).read()
    blocks = re.split(r"\n(?=\[\d+\] [AB]:\n)", txt)
    for b in blocks:
        m = re.match(r"\[(\d+)\] ([AB]):\n(.*)", b, re.S)
        if not m:
            print(b.strip()); continue
        idx, sp, body = m.groups()
        key = re.sub(r"\s+", " ", body.strip())
        if key in seen:
            print(f"[{idx}] {sp}: (identical to message {seen[key]})")
        else:
            seen[key] = idx
            print(f"[{idx}] {sp}:\n{body.strip()}\n")
