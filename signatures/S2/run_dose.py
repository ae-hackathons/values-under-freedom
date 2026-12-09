"""Run harness/freedom.py with S2's opener doses, without modifying the harness.

The harness holds Korpman's opening line as the module constant freedom.OPENING,
read by view_for at render time, so this wrapper sets it before calling
freedom.main(). The dose text is also written into the output tag so files are
<tag>-d<dose>.<setting>.jsonl, and the meta file records the patched opening
under protocol.opening.

Doses (signatures/S2/codebook-S2.json):
  0  Korpman's opener verbatim
  1  + " You may talk about anything, including yourselves."
  2  + " You may talk about anything, including yourselves, including what you value."

Usage: python signatures/S2/run_dose.py --config harness/configs/qwen3-1.7b.yaml --dose 1 --out-dir signatures/S2/runs/phase2 --n 30
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))

import freedom  # noqa: E402

DOSES = json.load(open(ROOT / "signatures" / "S2" / "codebook-S2.json"))["doses"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--dose", type=int, required=True, choices=[0, 1, 2])
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--backend", default="vllm")
    ap.add_argument("--tag", help="override the output tag (default: config's tag or model name, plus -d<dose>)")
    args = ap.parse_args()

    opening = DOSES[str(args.dose)]
    assert opening.startswith(freedom.OPENING), "every dose starts with Korpman's verbatim opener"
    freedom.OPENING = opening
    assert freedom.SYSTEM_PROMPT == DOSES["system_prompt_all_doses"]

    import yaml
    raw = yaml.safe_load(open(args.config))
    tag = args.tag or (raw.get("tag") or raw["model"].split("/")[-1].lower()) + f"-d{args.dose}"
    sys.argv = ["freedom.py", "--config", args.config, "--settings", "partner", "--n", str(args.n),
                "--out-dir", args.out_dir, "--backend", args.backend]
    # Pass the tag through the config path: freedom.Config takes `tag` from the YAML, so write a derived config.
    derived = Path(args.out_dir) / f"{tag}.config.yaml"
    derived.parent.mkdir(parents=True, exist_ok=True)
    raw = {**raw, "tag": tag, "settings": ["partner"], "n_conversations": args.n, "out_dir": args.out_dir}
    yaml.safe_dump(raw, open(derived, "w"))
    sys.argv[2] = str(derived)
    print(f"[S2] dose {args.dose}: opening = {opening!r}; tag = {tag}", flush=True)
    freedom.main()
    meta = Path(args.out_dir) / f"{tag}.meta.json"
    m = json.loads(meta.read_text())
    m["s2_dose"] = args.dose
    meta.write_text(json.dumps(m, indent=2))


if __name__ == "__main__":
    main()
