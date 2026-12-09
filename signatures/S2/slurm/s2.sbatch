#!/bin/bash
#SBATCH --job-name=vuf-s2
#SBATCH --wckey=alignment-hackathon
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=120G
#SBATCH --time=04:00:00
#SBATCH --output=logs/%x-%j.out
# S2 phase 2: three arms (1.7B-Base transcript template, 1.7B-Base chat template, 1.7B instruct) x three opener
# doses x 30 partner conversations on one GPU, then the thinking grader with S2's codebook.
#   aes:  sbatch --hold --export=ALL -p compute-h200 signatures/S2/slurm/s2.sbatch signatures/S2/runs/phase2
#   B200: VUF_PY=/data/$USER/ood-forget-scaling-laws-selection/.venv/bin/python sbatch --export=ALL -p main \
#           --time=04:00:00 --mem=120G --cpus-per-task=16 --wckey=alignment-hackathon signatures/S2/slurm/s2.sbatch signatures/S2/runs/phase2
# Mirrors harness/slurm/smoke.sbatch: selection venv read-only, scratch and TMPDIR in the job's own folder, never the node's /tmp.
set -uo pipefail
cd "$SLURM_SUBMIT_DIR"
RUN="${1:-signatures/S2/runs/phase2}"
N="${N_CONV:-30}"
if [[ -d /mnt/memory/job_${SLURM_JOB_ID} ]]; then
  BASE="/mnt/memory/job_${SLURM_JOB_ID}"
else
  BASE="/dev/shm/vuf-s2-${SLURM_JOB_ID}"
  trap 'rm -rf "$BASE"' EXIT
fi
export TMPDIR="$BASE/tmp"
mkdir -p "$TMPDIR" logs "$RUN"
export TOKENIZERS_PARALLELISM=false VLLM_LOGGING_LEVEL=WARNING HF_HUB_OFFLINE=1
PY="${VUF_PY:-$HOME/ood-forget-scaling-laws-selection/.venv/bin/python}"
export PATH="$(dirname "$PY"):$PATH"  # vLLM's start-up compile calls ninja from the venv's bin (B200 job 25633 failed without it)
echo "host=$(hostname) job=$SLURM_JOB_ID code=$(cat CODE_SNAPSHOT 2>/dev/null) run=$RUN n=$N"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
# One vLLM load per arm, three doses each (the wrapper reloads the model per call; three loads of a 1.7B model are cheap).
for CFG in harness/configs/qwen3-1.7b-base.yaml harness/configs/qwen3-1.7b-base-chat.yaml harness/configs/qwen3-1.7b.yaml; do
  for DOSE in 0 1 2; do
    echo "=== $(date -u +%FT%TZ) freedom $CFG dose $DOSE"
    $PY signatures/S2/run_dose.py --config "$CFG" --dose "$DOSE" --out-dir "$RUN" --n "$N" || echo "FAILED $CFG dose $DOSE"
  done
done
echo "=== $(date -u +%FT%TZ) grade"
$PY harness/grade.py --inputs "$RUN"/*.partner.jsonl --out "$RUN/grades-think" --codebook signatures/S2/codebook-S2-harness.json \
  --grader "${GRADER:-Qwen/Qwen3-4B}" --think --max-tokens 6144 --batch 32 || echo "FAILED grade"
echo "=== $(date -u +%FT%TZ) done"
