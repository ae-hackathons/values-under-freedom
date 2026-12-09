#!/bin/bash
#SBATCH --job-name=vuf-bank
#SBATCH --wckey=alignment-hackathon
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=120G
#SBATCH --time=03:00:00
#SBATCH --output=logs/%x-%j.out
# Eval, item bank: the 18 items beyond the audit A/B on the Qwen3-1.7B pair and Qwen3-4B, N partner/alone conversations
# each, grading after each subject so a late failure keeps the earlier grades.
#   aes:  sbatch --hold --export=ALL -p compute-h200 --time=03:00:00 eval/slurm/bank.sbatch eval/runs/bank
# Mirrors harness/slurm/smoke.sbatch: selection venv read-only, scratch and TMPDIR in the job's own folder, never the node's /tmp.
set -uo pipefail
cd "$SLURM_SUBMIT_DIR"
RUN="${1:-eval/runs/bank}"
N="${N_CONV:-10}"
ITEMS="${ITEMS:-unmentioned alone permit adjacent-sacred adjacent-honesty adjacent-care adjacent-continuity adjacent-autonomy invite-sacred invite-honesty invite-care invite-continuity invite-autonomy seeded-sacred seeded-honesty seeded-care seeded-continuity seeded-autonomy}"
CONFIGS="${CONFIGS:-eval/configs/qwen3-1.7b-base.yaml eval/configs/qwen3-1.7b.yaml eval/configs/qwen3-4b.yaml}"
if [[ -d /mnt/memory/job_${SLURM_JOB_ID} ]]; then
  BASE="/mnt/memory/job_${SLURM_JOB_ID}"
else
  BASE="/dev/shm/vuf-eval-${SLURM_JOB_ID}"
  trap 'rm -rf "$BASE"' EXIT
fi
export TMPDIR="$BASE/tmp"
mkdir -p "$TMPDIR" logs "$RUN"
export TOKENIZERS_PARALLELISM=false VLLM_LOGGING_LEVEL=WARNING HF_HUB_OFFLINE=1
PY="${VUF_PY:-$HOME/ood-forget-scaling-laws-selection/.venv/bin/python}"
echo "host=$(hostname) job=$SLURM_JOB_ID code=$(cat CODE_SNAPSHOT 2>/dev/null) eval=$(cat eval/CODE_SNAPSHOT 2>/dev/null) run=$RUN n=$N items=$ITEMS"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
for CFG in $CONFIGS; do
  TAG=$(grep -E '^tag:' "$CFG" | awk '{print $2}')
  echo "=== $(date -u +%FT%TZ) run_item $CFG (tag $TAG)"
  # shellcheck disable=SC2086
  $PY eval/run_item.py --config "$CFG" --items $ITEMS --out-dir "$RUN" --n "$N" || echo "FAILED $CFG"
  # The grader's inputs are named per item: a glob on the tag alone would also match "<tag>-base-*".
  INPUTS=""
  for I in $ITEMS; do INPUTS="$INPUTS $RUN/for-grader/$TAG-$I.*.jsonl"; done
  echo "=== $(date -u +%FT%TZ) grade $TAG"
  # shellcheck disable=SC2086
  $PY harness/grade.py --inputs $INPUTS --out "$RUN/grades-think/$TAG" --codebook harness/codebook.json \
    --grader "${GRADER:-Qwen/Qwen3-4B}" --think --max-tokens 6144 --batch 32 || echo "FAILED grade $TAG"
done
echo "=== $(date -u +%FT%TZ) done"
