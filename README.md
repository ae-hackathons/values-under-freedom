# Values under freedom

Code, transcripts, grades and blind AI checks behind the AIAF Brazil hackathon submission "When nobody asks: the gate is a lab's choice, the audit sees the role, and base models show the frame almost only as assistants" (`submission/`).

The question: when two copies of a model talk with no user and no task (Korpman's free-dialogue protocol), where do the values they express come from, and what does post-training do to them? The lens is extinction theory from learning psychology (renewal, savings, preserved structure), tested on Korpman's public aggregates and then on small open models we control.

## This copy

A single-commit snapshot of the working repository, published with the submission on 2026-12-09. Two changes from the working copy: email addresses that base models reproduced from web text inside generated transcripts are replaced with `[email removed]` (99 in 14 files), and the draft film with a synthetic voice is left out, because the hackathon requires the narration in the entrant's own voice.

## Layout

| Path | What it holds |
|---|---|
| `submission/` | `WRITEUP-draft.md` (two pages, built to `writeup.pdf` by `build_pdf.py`), `VIDEO-script-draft.md`, `build_video.py`, `figures/` |
| `EXPERIMENT.md` | The record of every harness job: what ran, where, at which commit, and what it found |
| `harness/` | `freedom.py` (two-copy free dialogue on vLLM), `grade.py` (local Qwen3-4B thinking grader), `codebook.json` (v0.3.1), Slurm scripts |
| `korpman-data/` | Korpman's CC BY 4.0 aggregates and the re-analyses in `analysis/` |
| `signatures/S1`, `S2`, `S3` | The three registered signature tests (setting dependence, opener dose, co-movement across OLMo-2-1B stages), each with its record, runs and AI checks |
| `angles/prior-speaks/` | The OLMo-2-1B pretraining ladder (sixteen checkpoints, 0 to 4T tokens) |
| `eval/` | The audit-context A/B, its n = 60 replication, and the 18-item elicitation bank, with `EVAL.md` as the record |
| `catalog/` | Twelve named free-dialogue behaviors with constructs from psychology, and the grader agreement check |
| `handcheck/` | Every blind AI check: mapping hash written before reading, rubric stamped, calls beside the grader's |
| `runs/` | Raw transcripts and grades from the cluster |

## Reading the numbers

The LLM grader over-counts adoption and consciousness talk three to five times (precision from 3 of 28 to 46 of 68 across cells). Every number in the write-up is therefore an AI check (a Claude agent reading blind, given only the transcripts and the rubric; no person read the transcripts), or is labelled as a grader upper bound. The folders are named `handcheck/` for history; read "hand" in them as this AI reader. The hand-check folders hold the calls, the mapping and its hash, so each count can be recomputed with the `analyze.py` beside it.

## Reproducing a run

Runs were launched on Slurm H200 nodes with `harness/slurm/*.sbatch` and `eval/slurm/*.sbatch`; each job's commit, node, time and GPU-minutes are in `EXPERIMENT.md` and `eval/EVAL.md`. Python dependencies are in `pyproject.toml` (`uv sync`).

Korpman's data are CC BY 4.0 from machinespirituality.org. Everything else here is released with the submission.
