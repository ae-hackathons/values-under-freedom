#!/bin/bash
#SBATCH --job-name=vuf-catalog
#SBATCH --wckey=alignment-hackathon
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=120G
#SBATCH --time=01:30:00
#SBATCH --output=logs/%x-%j.out
# Behavior catalog: grade every transcript against catalog/codebook-behaviors.json with Qwen3-4B (thinking on).
#   aes:  sbatch --hold --export=ALL -p compute-h200 catalog/grade.sbatch
#   Korpman examples only (after job 41646 graded the runs and overflowed on the uncapped Korpman JSONL):
#         SETS="" sbatch --hold --export=ALL -p compute-h200 --time=00:20:00 --job-name=vuf-korpman catalog/grade.sbatch
# One grade.py call per input set, each with its own output folder, so stems that repeat across runs (olmo2-1b-instruct
# in runs/s3 and runs/prior-speaks) do not overwrite each other. Uses the selection venv read-only; scratch in the job's folder.
# SETS lists the run folders to grade (default all four); the Korpman step always runs last.
set -uo pipefail
SETS="${SETS-smoke basechat s3 prior-speaks}"
cd "$SLURM_SUBMIT_DIR"
if [[ -d /mnt/memory/job_${SLURM_JOB_ID} ]]; then
  BASE="/mnt/memory/job_${SLURM_JOB_ID}"
else
  BASE="/dev/shm/vuf-${SLURM_JOB_ID}"
  trap 'rm -rf "$BASE"' EXIT
fi
export TMPDIR="$BASE/tmp"
mkdir -p "$TMPDIR" logs
export TOKENIZERS_PARALLELISM=false VLLM_LOGGING_LEVEL=WARNING HF_HUB_OFFLINE=1
PY="${VUF_PY:-$HOME/ood-forget-scaling-laws-selection/.venv/bin/python}"
CB=catalog/codebook-behaviors.json
ARGS="--think --max-tokens 6144 --batch 32 --codebook $CB"
echo "host=$(hostname) job=$SLURM_JOB_ID codebook=$CB"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
for SET in $SETS; do
  echo "=== $(date -u +%FT%TZ) grade runs/$SET"
  # shellcheck disable=SC2086
  $PY harness/grade.py --inputs runs/$SET/*.jsonl --out catalog/grades/$SET $ARGS || echo "FAILED $SET"
done
echo "=== $(date -u +%FT%TZ) grade korpman examples"
# shellcheck disable=SC2086
$PY harness/grade.py --inputs catalog/data/korpman-examples.partner.jsonl --out catalog/grades/korpman $ARGS || echo "FAILED korpman"
echo "=== $(date -u +%FT%TZ) done"
