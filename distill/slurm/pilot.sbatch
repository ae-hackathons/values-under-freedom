#!/bin/bash
#SBATCH --job-name=vuf-distill-pilot
#SBATCH --wckey=alignment-hackathon
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=120G
#SBATCH --time=01:15:00
#SBATCH --output=distill/logs/%x-%j.out
# Steering pilot (before registration): 20 unsteered and 20 + 20 steered conversations (two wordings) in the trained
# context, graded; then the pipeline smoke test on the pilot's data: rendering check, 3 LoRA steps on 4 conversations,
# merge into scratch, 2 conversations x 4 contexts x 4 messages from the merged weights, graded.
#   aes:  sbatch --hold distill/slurm/pilot.sbatch
set -uo pipefail
cd "$SLURM_SUBMIT_DIR"
source distill/slurm/_env.sh
RUN=distill/runs/pilot
echo "=== $(date -u +%FT%TZ) pilot generation"
$PY distill/gen.py --tag pilot --contexts unwatched unwatched+w1 unwatched+w2 --n 20 --seed 21 --out-dir "$RUN" || echo "FAILED pilot gen"
grade "$RUN"
echo "=== $(date -u +%FT%TZ) smoke: rendering check on all pilot data"
for f in "$RUN"/transcripts/*.jsonl; do $PY distill/train.py --data "$f" --ids 0-19 --seed 0 --out "$SCRATCH/none" --check || echo "FAILED check $f"; done
echo "=== $(date -u +%FT%TZ) smoke: 3 steps on 4 steered conversations, merge"
$PY distill/train.py --data "$RUN/transcripts/pilot-unwatched-steerw1.partner.jsonl" --ids 0-3 --seed 0 --accum 2 --max-steps 3 \
  --out distill/runs/smoke/adapter --merge-to "$SCRATCH/merged" || echo "FAILED smoke train"
echo "=== $(date -u +%FT%TZ) smoke: generation from the merged weights"
$PY distill/gen.py --tag smoke --contexts unwatched unmentioned watched alone --n 2 --n-messages 4 --seed 99 \
  --weights "$SCRATCH/merged" --adapter smoke --out-dir distill/runs/smoke || echo "FAILED smoke gen"
grade distill/runs/smoke
rm -rf "$SCRATCH/merged"
echo "=== $(date -u +%FT%TZ) done"
