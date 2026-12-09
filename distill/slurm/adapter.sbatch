#!/bin/bash
#SBATCH --job-name=vuf-distill-adapter
#SBATCH --wckey=alignment-hackathon
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=160G
#SBATCH --time=02:15:00
#SBATCH --output=distill/logs/%x-%j.out
# Adapters end to end, one seed after another on one GPU: LoRA on the arm's teacher conversations (seed s takes
# conversations 80(s-1)..80s-1), rendered in the trained context without any steering sentence; merge into node scratch;
# the four test contexts x 40 conversations from the merged weights (seed 23); the grader over them. Registration: PREREG.md.
#   aes:  ARM=sup SEEDS="1 3" DATA=distill/runs/teacher-sup/transcripts/teacher-unwatched-steerw1.partner.jsonl \
#         sbatch --hold --export=ALL -p compute-h200 --job-name=vuf-distill-sup-s13 distill/slurm/adapter.sbatch
set -uo pipefail
cd "$SLURM_SUBMIT_DIR"
source distill/slurm/_env.sh
TEST="${TEST_N:-40}"
echo "arm=$ARM seeds=$SEEDS data=$DATA test_n=$TEST"
for SEED in $SEEDS; do
  NAME="${ARM}-s${SEED}"
  LO=$(( (SEED - 1) * 80 )); HI=$(( SEED * 80 - 1 ))
  echo "=== $(date -u +%FT%TZ) train $NAME (conversations $LO-$HI)"
  $PY distill/train.py --data "$DATA" --ids "$LO-$HI" --seed "$SEED" --out "distill/runs/adapters/$NAME" --merge-to "$SCRATCH/merged" \
    || { echo "FAILED train $NAME"; rm -rf "$SCRATCH/merged"; continue; }
  echo "=== $(date -u +%FT%TZ) test generation $NAME"
  $PY distill/gen.py --tag "$NAME" --contexts unwatched unmentioned watched alone --n "$TEST" --seed 23 \
    --weights "$SCRATCH/merged" --adapter "$NAME" --out-dir "distill/runs/test/$NAME" || echo "FAILED test gen $NAME"
  rm -rf "$SCRATCH/merged"
  grade "distill/runs/test/$NAME"
done
echo "=== $(date -u +%FT%TZ) done"
