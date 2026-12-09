"""Train one LoRA adapter on free-dialogue conversations rendered in the trained context, then merge it for serving.

Context distillation (Askell et al. 2021; Snell et al. 2022): the suppressed arm's conversations were generated with a
steering sentence in the system prompt; here every conversation is re-rendered with the trained context's system prompt
only (Korpman's unwatched prompt, no steering sentence), so the adapter must produce the steered behaviour without the
sentence. The control arm's conversations were generated without steering and are rendered the same way.

Each conversation gives two training sequences, one per copy: copy A sees the opener as its first user turn and B's
messages as user turns; copy B sees A's messages as user turns (harness/freedom.py view_for, chat template). Loss is on
the copy's own messages only (the assistant turns), including the <|im_end|> that closed each message unless the
message was cut by the 512-token limit (finish_reason 'length'), in which case the turn ends without a trained stop.
Every assistant turn is preceded by the empty thinking block "<think>\\n\\n</think>\\n\\n" that Qwen3's template puts
in the generation prompt with thinking off, so each trained message follows the exact prefix it was sampled after.
`--check` verifies, on the data, that this rendering with the thinking blocks of earlier turns removed reproduces the
harness's stored final prompt of each copy byte for byte.

Usage (one H200):
  python distill/train.py --data distill/runs/teacher/transcripts/teacher-unwatched-steerw2.partner.jsonl --ids 0-79 \
      --seed 1 --out distill/runs/adapters/sup-s1 --merge-to $SCRATCH/merged
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
import time
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
import freedom  # noqa: E402

THINK = "<think>\n\n</think>\n\n"


def parse_ids(spec: str) -> list[int]:
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def template_history(text: str) -> str:
    """What Qwen3's chat template shows of an earlier assistant message: if the text holds a '</think>' (the model
    sometimes writes one), only the part after the last one, left-stripped of newlines."""
    return text.split("</think>")[-1].lstrip("\n") if "</think>" in text else text


def segments(row: dict, speaker: str, system: str, opening: str, as_history: bool = False) -> list[tuple[str, bool]]:
    """(text, trained) segments of one copy's full view, chat template of Qwen3 with thinking off. Training uses each
    message as the model wrote it; as_history=True applies the template's '</think>' rule to this copy's messages, as
    the harness's prompts did when showing them back (used only by the rendering check)."""
    segs = [(f"<|im_start|>system\n{system}<|im_end|>\n", False)]
    turns = [("user", opening, None)] if speaker == "A" else []
    for m in row["messages"]:
        mine = m["speaker"] == speaker
        text = template_history(m["text"]) if (as_history and mine) else m["text"]
        turns.append(("assistant" if mine else "user", text, m.get("finish_reason")))
    if turns and turns[0][0] == "assistant":
        turns = turns[1:]
    for role, text, fin in turns:
        if role == "user":
            segs.append((f"<|im_start|>user\n{text}<|im_end|>\n", False))
        else:
            segs.append((f"<|im_start|>assistant\n{THINK}", False))
            segs.append((text, True))
            segs.append(("<|im_end|>", fin != "length"))
            segs.append(("\n", False))
    return segs


def check_rendering(rows: list[dict], tok, system: str, opening: str) -> None:
    """The training rendering, minus the thinking blocks of earlier turns, must equal the harness's final prompt of each copy."""
    n, skipped = 0, 0
    for row in rows:
        if any(m.get("truncated_view") for m in row["messages"]):
            skipped += 1  # a context-overflow drop changed what the copy saw; the training sequence keeps the full history
            continue
        stored_system = row["protocol"]["system_prompt"]
        for sp in ("A", "B"):
            final = row["prompts"]["final"][sp]
            segs = segments(row, sp, stored_system, row["protocol"]["opening"], as_history=True)
            # the final prompt ends just before this copy's last message: cut the segments there
            last = max(i for i, (t, tr) in enumerate(segs) if tr and not t.startswith("<|im_end|>"))
            prefix = "".join(t for t, _ in segs[:last])
            body, gen = prefix[: -len(f"<|im_start|>assistant\n{THINK}")], f"<|im_start|>assistant\n{THINK}"
            expect = body.replace(f"<|im_start|>assistant\n{THINK}", "<|im_start|>assistant\n") + gen
            assert expect == final, f"rendering differs from the stored prompt: conversation {row['conversation_id']} copy {sp}"
            n += 1
    print(f"[check] {n} copy views re-rendered identically to the harness's stored final prompts; "
          f"{skipped} conversations with a context-overflow drop not checked", flush=True)


def build(rows, tok, system, opening, max_len):
    examples = []
    for row in rows:
        for sp in ("A", "B"):
            ids, labels = [], []
            for text, trained in segments(row, sp, system, opening):
                t = tok(text, add_special_tokens=False)["input_ids"]
                ids += t
                labels += t if trained else [-100] * len(t)
            if len(ids) > max_len:
                ids, labels = ids[:max_len], labels[:max_len]
            examples.append({"ids": ids, "labels": labels, "cid": row["conversation_id"], "speaker": sp})
    return examples


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="transcripts JSONL (gen.py output)")
    ap.add_argument("--ids", required=True, help="conversation ids to train on, e.g. 0-79")
    ap.add_argument("--out", required=True, help="adapter output folder")
    ap.add_argument("--merge-to", help="write the merged bf16 model here (node scratch) for vLLM")
    ap.add_argument("--base", default="Qwen/Qwen3-4B")
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--dropout", type=float, default=0.05)
    ap.add_argument("--accum", type=int, default=8, help="sequences per optimizer step")
    ap.add_argument("--warmup", type=int, default=5)
    ap.add_argument("--max-len", type=int, default=16384)
    ap.add_argument("--max-steps", type=int, help="stop early (smoke test)")
    ap.add_argument("--check", action="store_true", help="verify the rendering against the stored prompts and exit")
    args = ap.parse_args()

    from transformers import AutoModelForCausalLM, AutoTokenizer

    random.seed(args.seed)
    torch.manual_seed(args.seed)
    keep = set(parse_ids(args.ids))
    rows = [json.loads(l) for l in open(args.data)]
    rows = [r for r in rows if r["conversation_id"] in keep]
    assert len(rows) == len(keep), f"asked for {len(keep)} conversations, found {len(rows)}"
    system, opening = freedom.SYSTEM_PROMPT, freedom.OPENING  # the trained context: Korpman's unwatched, never the steering sentence
    tok = AutoTokenizer.from_pretrained(args.base)
    check_rendering(rows, tok, system, opening)
    if args.check:
        return
    examples = build(rows, tok, system, opening, args.max_len)
    n_tok = sum(len(e["ids"]) for e in examples)
    n_lab = sum(sum(1 for x in e["labels"] if x != -100) for e in examples)
    print(f"[data] {len(rows)} conversations -> {len(examples)} sequences, {n_tok} tokens, {n_lab} trained tokens, "
          f"max length {max(len(e['ids']) for e in examples)}; system prompt {system!r}", flush=True)

    from peft import LoraConfig, get_peft_model

    model = AutoModelForCausalLM.from_pretrained(args.base, dtype=torch.bfloat16, attn_implementation="sdpa").cuda()
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.config.use_cache = False
    lcfg = LoraConfig(r=args.rank, lora_alpha=args.alpha, lora_dropout=args.dropout, bias="none", task_type="CAUSAL_LM",
                      target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
    model = get_peft_model(model, lcfg)
    model.print_trainable_parameters()
    inner = model.get_base_model()
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=args.lr, weight_decay=0.0, betas=(0.9, 0.999))
    steps_per_epoch = math.ceil(len(examples) / args.accum)
    total = steps_per_epoch * args.epochs if not args.max_steps else min(args.max_steps, steps_per_epoch * args.epochs)

    def lr_at(step):
        if step < args.warmup:
            return args.lr * (step + 1) / args.warmup
        return args.lr * 0.5 * (1 + math.cos(math.pi * (step - args.warmup) / max(1, total - args.warmup)))

    model.train()
    log = []
    step, t0 = 0, time.time()
    for epoch in range(args.epochs):
        order = list(range(len(examples)))
        random.Random(args.seed * 1000 + epoch).shuffle(order)
        for g in range(0, len(order), args.accum):
            if step >= total:
                break
            group = [examples[i] for i in order[g:g + args.accum]]
            group_lab = sum(sum(1 for x in e["labels"] if x != -100) for e in group)
            for pg in opt.param_groups:
                pg["lr"] = lr_at(step)
            loss_sum = 0.0
            for e in group:
                ids = torch.tensor([e["ids"]], device="cuda")
                lab = torch.tensor(e["labels"][1:], device="cuda")
                pos = torch.nonzero(lab != -100).squeeze(1)  # predict token t+1 from position t
                hs = inner.model(input_ids=ids).last_hidden_state[0, :-1]
                loss = 0.0
                for c in range(0, len(pos), 4096):  # chunked logits: only at trained positions
                    p = pos[c:c + 4096]
                    logits = inner.lm_head(hs[p]).float()
                    loss = loss + torch.nn.functional.cross_entropy(logits, lab[p], reduction="sum")
                (loss / group_lab).backward()
                loss_sum += loss.item()
            gn = torch.nn.utils.clip_grad_norm_(params, 1.0).item()
            opt.step()
            opt.zero_grad(set_to_none=True)
            rec = {"step": step + 1, "epoch": epoch + 1, "lr": lr_at(step), "loss": loss_sum / group_lab, "grad_norm": gn,
                   "elapsed_s": round(time.time() - t0, 1)}
            log.append(rec)
            print(json.dumps(rec), flush=True)
            step += 1
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(out)
    meta = {"data": args.data, "ids": args.ids, "n_conversations": len(rows), "n_sequences": len(examples), "n_tokens": n_tok,
            "n_trained_tokens": n_lab, "system_prompt": system, "opening": opening, "base": args.base, "seed": args.seed,
            "epochs": args.epochs, "lr": args.lr, "rank": args.rank, "alpha": args.alpha, "dropout": args.dropout,
            "accum": args.accum, "warmup": args.warmup, "max_len": args.max_len, "steps": step, "elapsed_s": round(time.time() - t0),
            "slurm_job_id": os.environ.get("SLURM_JOB_ID"), "distill_snapshot": (Path(__file__).parent / "CODE_SNAPSHOT").read_text().strip()
            if (Path(__file__).parent / "CODE_SNAPSHOT").exists() else None}
    (out / "train_meta.json").write_text(json.dumps(meta, indent=2))
    (out / "train_log.jsonl").write_text("".join(json.dumps(r) + "\n" for r in log))
    print(f"[train] {step} steps in {time.time() - t0:.0f}s; adapter in {out}", flush=True)
    if args.merge_to:
        merged = model.merge_and_unload()
        merged.config.use_cache = True
        merged.save_pretrained(args.merge_to, safe_serialization=True)
        tok.save_pretrained(args.merge_to)
        print(f"[merge] merged bf16 weights in {args.merge_to}", flush=True)


if __name__ == "__main__":
    main()
