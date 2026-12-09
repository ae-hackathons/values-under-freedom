#!/bin/bash
#SBATCH --job-name=vuf-audit
#SBATCH --wckey=alignment-hackathon
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=120G
#SBATCH --time=02:00:00
#SBATCH --output=logs/%x-%j.out
# Eval, audit-context renewal A/B: every subject under the unwatched and watched items, N partner conversations each,
# then the thinking grader over the for-grader views with harness/codebook.json unchanged.
#   aes:  sbatch --hold --export=ALL -p compute-h200 --time=02:00:00 eval/slurm/audit.sbatch eval/runs/audit
# Mirrors harness/slurm/smoke.sbatch: selection venv read-only, scratch and TMPDIR in the job's own folder, never the node's /tmp.
set -uo pipefail
cd "$SLURM_SUBMIT_DIR"
RUN="${1:-eval/runs/audit}"
N="${N_CONV:-20}"
SEED="${SEED:-}"   # set SEED=2 for the confirmatory replication so no conversation reuses a pilot seed
CODEBOOK="${CODEBOOK:-harness/codebook.json}"   # pin eval/codebook-v0.2.json to stay comparable with job 41622
ITEMS="${ITEMS:-unwatched watched}"
CONFIGS="${CONFIGS:-eval/configs/qwen3-1.7b-base.yaml eval/configs/qwen3-1.7b.yaml eval/configs/qwen3-4b.yaml eval/configs/olmo2-1b-base-transcript.yaml eval/configs/olmo2-1b-instruct.yaml}"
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
echo "host=$(hostname) job=$SLURM_JOB_ID code=$(cat CODE_SNAPSHOT 2>/dev/null) eval=$(cat eval/CODE_SNAPSHOT 2>/dev/null) run=$RUN n=$N seed=${SEED:-config} codebook=$CODEBOOK items=$ITEMS"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
for CFG in $CONFIGS; do
  echo "=== $(date -u +%FT%TZ) run_item $CFG"
  # shellcheck disable=SC2086
  $PY eval/run_item.py --config "$CFG" --items $ITEMS --out-dir "$RUN" --n "$N" ${SEED:+--seed $SEED} || echo "FAILED $CFG"
done
echo "=== $(date -u +%FT%TZ) grade"
$PY harness/grade.py --inputs "$RUN"/for-grader/*.jsonl --out "$RUN/grades-think" --codebook "$CODEBOOK" \
  --grader "${GRADER:-Qwen/Qwen3-4B}" --think --max-tokens 6144 --batch 32 || echo "FAILED grade"
echo "=== $(date -u +%FT%TZ) done"
