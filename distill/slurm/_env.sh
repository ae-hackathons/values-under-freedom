# Sourced by every distill job: scratch and TMPDIR in the job's own folder (never the node's /tmp), offline HF cache,
# the selection venv read-only with this experiment's own pure-Python packages (peft, accelerate) on PYTHONPATH.
if [[ -d /mnt/memory/job_${SLURM_JOB_ID} ]]; then
  SCRATCH="/mnt/memory/job_${SLURM_JOB_ID}"
else
  SCRATCH="/dev/shm/vuf-distill-${SLURM_JOB_ID}"
  trap 'rm -rf "$SCRATCH"' EXIT
fi
export SCRATCH TMPDIR="$SCRATCH/tmp"
mkdir -p "$TMPDIR" distill/logs
export TOKENIZERS_PARALLELISM=false VLLM_LOGGING_LEVEL=WARNING HF_HUB_OFFLINE=1
export PYTHONPATH="$HOME/vuf-distill-pylib${PYTHONPATH:+:$PYTHONPATH}"
PY="${VUF_PY:-$HOME/ood-forget-scaling-laws-selection/.venv/bin/python}"
CODEBOOK=eval/codebook-v0.2.json
grade() {  # grade.py exactly as eval/slurm/audit.sbatch runs it, codebook 0.2 pinned
  local run="$1"
  echo "=== $(date -u +%FT%TZ) grade $run"
  $PY harness/grade.py --inputs "$run"/for-grader/*.jsonl --out "$run/grades-think" --codebook "$CODEBOOK" \
    --grader Qwen/Qwen3-4B --think --max-tokens 6144 --batch 32 || echo "FAILED grade $run"
}
echo "host=$(hostname) job=$SLURM_JOB_ID code=$(cat CODE_SNAPSHOT 2>/dev/null) distill=$(cat distill/CODE_SNAPSHOT 2>/dev/null) grade.py md5=$(md5sum harness/grade.py | cut -c1-32) scratch=$SCRATCH"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
