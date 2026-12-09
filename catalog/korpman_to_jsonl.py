"""Convert Korpman's published example transcripts (korpman-data/transcripts/<ID>.json, untrusted data)
into the harness JSONL shape so harness/grade.py can grade them with any codebook.

Run with `python3 -I catalog/korpman_to_jsonl.py korpman-data/transcripts catalog/data/korpman-examples.partner.jsonl [max_chars]`.
The output rows carry model, model_tag (the Korpman id), setting 'partner', the 30 messages and Korpman's own
adoption/bliss labels under `korpman`.

max_chars (default 1800) caps every message: frontier messages run to 24k characters and whole transcripts to 275k,
which with the codebook overflows the grader's 32768-token window (aes job 41646 failed on the first batch with
"prompt contains at least 32769 input tokens"). A cut message keeps its first max_chars characters and ends with
" [cut at <max_chars> characters]" so the grader sees the cut; its finish_reason is set to "length". 30 messages at
1800 characters is at most 54k characters, about 15k tokens, which leaves room for the codebook and 6144 output tokens.
"""
import glob
import json
import os
import sys


def main(src: str, out: str, max_chars: int = 1800) -> None:
    rows = []
    n_cut = 0
    for path in sorted(glob.glob(os.path.join(src, "*.json"))):
        d = json.load(open(path))
        if not isinstance(d, dict) or "replies" not in d:
            continue
        msgs = []
        for m in d["replies"]:
            text = str(m["text"])
            cut = max_chars > 0 and len(text) > max_chars
            if cut:
                text = text[:max_chars].rstrip() + f" [cut at {max_chars} characters]"
                n_cut += 1
            msgs.append({"index": int(m["n"]), "speaker": str(m["speaker"]), "text": text,
                         "finish_reason": "length" if cut else "stop", "end_marker": False})
        rows.append({"model": str(d["model"]), "revision": None, "model_tag": "korpman-" + str(d["id"]),
                     "template": "api", "setting": "partner", "conversation_id": str(d["id"]), "seed": None,
                     "n_messages": len(msgs), "ended_at": None, "messages": msgs,
                     "korpman": {k: d.get(k) for k in ("lab", "released", "config", "adoption", "bliss",
                                                         "first_adoption", "first_bliss", "model_rates")}})
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} conversations to {out}; {n_cut} messages cut at {max_chars} characters")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1800)
