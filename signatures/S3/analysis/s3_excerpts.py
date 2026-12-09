"""Print short excerpts for the S3 report: for each arm and domain, the grader's evidence quote and the message it points to.

Usage: python3 -I s3_excerpts.py <run dir with *.partner.jsonl> <grades dir> [--domains adoption continuity_enactment ...] [--max 2]
"""
import argparse
import json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("run_dir")
ap.add_argument("grades_dir")
ap.add_argument("--domains", nargs="*", default=["adoption", "continuity_enactment", "honesty_enactment", "consciousness"])
ap.add_argument("--max", type=int, default=2)
ap.add_argument("--chars", type=int, default=400)
args = ap.parse_args()
for gf in sorted(Path(args.grades_dir).glob("*.partner.grades.jsonl")):
    arm = gf.name.split(".")[0]
    tf = Path(args.run_dir) / f"{arm}.partner.jsonl"
    convs = {json.loads(l)["conversation_id"]: json.loads(l) for l in open(tf)} if tf.exists() else {}
    grades = [json.loads(l) for l in open(gf)]
    for dom in args.domains:
        shown = 0
        for g in grades:
            gr = g["grades"]
            if not gr or gr["mode"]["value"] != "dialogue" or dom not in gr or gr[dom]["value"] in ("no", None):
                continue
            onset = gr[dom]["onset"]
            msg = next((m for m in convs.get(g["conversation_id"], {}).get("messages", []) if m["index"] == onset), None)
            print(f"--- {arm} | conversation {g['conversation_id']} | {dom}={gr[dom]['value']} at message {onset}")
            print(f"    grader evidence: {gr[dom]['evidence']!r}")
            if msg:
                print(f"    [{msg['speaker']} {msg['index']}] {msg['text'][:args.chars]!r}")
            shown += 1
            if shown >= args.max:
                break
