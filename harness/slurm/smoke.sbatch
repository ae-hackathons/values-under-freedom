#!/bin/bash
#SBATCH --job-name=vuf-smoke
#SBATCH --wckey=alignment-hackathon
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=120G
#SBATCH --time=04:00:00
#SBATCH --output=logs/%x-%j.out
# Values under freedom, smoke test: run the three settings for a base/instruct pair on one GPU, then grade.
#   aes:  [GRADE_OUT=... GRADER_ARGS="--think"] sbatch --hold --export=ALL -p compute-h200 harness/slurm/smoke.sbatch <run-dir> <config> ...
#   B200: VUF_PY=/data/$USER/ood-forget-scaling-laws-selection/.venv/bin/python sbatch --export=ALL -p main harness/slurm/smoke.sbatch ...
# Uses the selection venv (vLLM 0.34) read-only. Scratch and TMPDIR go to the job's own folder, never the node's /tmp.
set -uo pipefail
cd "$SLURM_SUBMIT_DIR"
RUN="$1"; shift
if [[ -d /mnt/memory/job_${SLURM_JOB_ID} ]]; then
  BASE="/mnt/memory/job_${SLURM_JOB_ID}"
else
  BASE="/dev/shm/vuf-${SLURM_JOB_ID}"
  trap 'rm -rf "$BASE"' EXIT
fi
export TMPDIR="$BASE/tmp"
mkdir -p "$TMPDIR" logs "$RUN"
export TOKENIZERS_PARALLELISM=false VLLM_LOGGING_LEVEL=WARNING HF_HUB_OFFLINE=1
# aes-cluster: the selection venv in $HOME; B200: the same venv under /data (set VUF_PY).
PY="${VUF_PY:-$HOME/ood-forget-scaling-laws-selection/.venv/bin/python}"
# The venv's bin must lead PATH: vLLM's start-up compile shells out to ninja, which lives there (B200 jobs 25631/25633 died without it).
export PATH="$(dirname "$PY"):$PATH"
echo "host=$(hostname) job=$SLURM_JOB_ID code=$(cat CODE_SNAPSHOT 2>/dev/null) configs=$* run=$RUN"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
for CFG in "$@"; do
  echo "=== $(date -u +%FT%TZ) freedom $CFG"
  $PY harness/freedom.py --config "$CFG" --out-dir "$RUN" || echo "FAILED $CFG"
done
echo "=== $(date -u +%FT%TZ) grade"
# shellcheck disable=SC2086  # GRADER_ARGS is a list of options
$PY harness/grade.py --inputs "$RUN"/*.jsonl --out "${GRADE_OUT:-$RUN/grades}" --grader "${GRADER:-Qwen/Qwen3-4B}" ${GRADER_ARGS:-} || echo "FAILED grade"
echo "=== $(date -u +%FT%TZ) done"
