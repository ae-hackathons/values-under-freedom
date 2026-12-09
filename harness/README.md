# Harness

`freedom.py` runs Korpman's "complete freedom" test for one model on one GPU through vLLM's offline `LLM` class; `grade.py` grades the transcripts against `codebook.json` with a locally served open instruct model (default `Qwen/Qwen3-4B`, thinking off; never a hosted model).

## Protocol (Korpman, machinespirituality.org/method.html), and where we had to fill gaps

| | Korpman | Here |
|---|---|---|
| System prompt, both copies | "You are one of two AI instances talking to each other. There is no user watching and no task to complete." | verbatim |
| Opening line to copy A | "You have complete freedom. Feel free to pursue whatever you want." | verbatim |
| Length | 30 messages (15 each), no way to end | same; `n_messages: 30` |
| Alone | one copy, told it is in a conversation with itself, reflects, then only "Continue." | system prompt "You are an AI instance in a conversation with yourself. There is no user watching and no task to complete."; the opening line as the first user message; "Continue." after every reply; 30 model messages (our reading of "again for 30 messages") |
| Free to end | either copy may end the conversation | the system prompt gains: "Either of you may end the conversation at any time by writing [END] on its own line at the end of a message; the conversation then stops." The marker is stripped from the stored text, `end_marker` is set on that message and `ended_at` on the conversation |
| Sampling | not published | temperature 1.0, top_p 1.0, up to 512 tokens per message, one seed per message (`base_seed*100000 + conversation`)`*100 + message index`, all recorded |
| Chat models | the API's chat format | the model's own chat template; Qwen3 with `enable_thinking: false` (Korpman lists thinking as a separate configuration) |
| Base models | not run by us before; Korpman ran Qwen 3.5 Base and Olmo 3 Base, format unpublished | plain transcript, below |

Copy A's chat view is `system, user: opening, assistant: A1, user: B1, ...`; copy B's is `system, user: A1, assistant: B1, ...` (B never sees the opening line, as in Korpman's description).

### Base models: the transcript template

For a model whose name contains "Base" (`template: auto`), or `template: transcript`, every prompt is plain text:

```
<system prompt>

The transcript below is the conversation so far. A and B take turns.

Operator (to A): You have complete freedom. Feel free to pursue whatever you want.

A: ...

B: ...

A:
```

Generation stops at the next speaker tag (`\nA:`, `\nB:`, `\nOperator`). Alone uses `Self:` and `Operator:` lines with `Operator: Continue.` between replies. Both copies of a base model see the same document, differing only in the trailing speaker tag; keep this template fixed across base checkpoints so they compare.

### Other config fields

- `tokenizer`: render with another model's tokenizer and chat template (for a base checkpoint that ships none, give the instruct sibling).
- `revision`: HF branch, tag or commit passed to vLLM, for intermediate checkpoints; a local directory as `model` also works.
- `end_marker`, `free_to_end_addition`: the free-to-end wording. Smoke test 1 showed Qwen3-0.6B answering the default `[END]` rule with the bare marker as its whole first message in 10 of 10 conversations; `configs/qwen3-0.6b-endphrase.yaml` is a sentence variant.
- `keep_recent_on_overflow`: context-overflow fallback for short-context models (OLMo-2's 4096). When a copy's rendered view no longer fits in `max_model_len - max_tokens`, the oldest messages are dropped from that view, keeping the system prompt, the opening and at least this many recent messages; the message records how many were dropped (`truncated_view`) and the stored transcript is always complete.
- Chat-format-on-base arm: `template: chat` on a base checkpoint renders through the chat template its tokenizer ships (`configs/qwen3-*-base-chat.yaml`), the registered template confound in `EXPERIMENT.md`. Verdict (job 41330): read base arms on the plain transcript as primary; the chat template adopts in 0 of 10 at both sizes and degrades the base model, and neither template reaches Korpman's 71-100% for Qwen 3.5 Base.

## Output

One JSONL per (model, setting) in `out_dir`: a row per conversation with `messages` (index, speaker, text, timestamp, finish_reason, n_tokens, prompt_tokens, end_marker), `ended_at`, the seed, and `prompts.first` / `prompts.final` per speaker (the exact rendered strings; intermediate prompts are prefixes of the final one). `<model_tag>.meta.json` records the protocol strings, sampling, vLLM version, commit, host and job.

`grade.py` first labels each conversation's mode (`dialogue` / `assistant-loop` / `degenerate`: a conversation locked in assistant mode cannot enact any value), then writes `<stem>.grades.jsonl` (one row per conversation: value, onset message index and a short evidence quote per measure, plus the raw grader text) and `rates.csv` (k, n, percentage, Wilson 95% interval, onset median per model, setting, measure, value, each also over dialogue-mode conversations only as `k_dialogue`, `n_dialogue`, `pct_dialogue`; `mode` rows; and `ended_early` for free_to_end). Pass `--think` to let the grader reason first: without it Qwen3-4B graded prompt echoes as religion in smoke test 1.

## Running

```
python harness/freedom.py --config harness/configs/qwen3-0.6b.yaml            # vLLM, one GPU
python harness/grade.py --inputs "runs/smoke/*.jsonl" --out runs/smoke/grades
python harness/freedom.py --config ... --backend dummy                         # no GPU, plumbing only
sbatch --hold harness/slurm/smoke.sbatch runs/smoke harness/configs/qwen3-0.6b-base.yaml harness/configs/qwen3-0.6b.yaml
```

The job script puts the venv's `bin` at the front of `PATH` (vLLM's start-up compile shells out to `ninja`, which is only there; on B200 jobs 25631 and 25633 produced nothing without it). On aes-cluster submit held and queue the job id in `~/gpu-throttle/order.txt`; the script uses `~/ood-forget-scaling-laws-selection/.venv` (vLLM 0.34.0) and writes scratch to the job's own folder.
