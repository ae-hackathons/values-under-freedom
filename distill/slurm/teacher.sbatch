#!/bin/bash
#SBATCH --job-name=vuf-distill-teacher
#SBATCH --wckey=alignment-hackathon
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=120G
#SBATCH --time=02:00:00
#SBATCH --output=distill/logs/%x-%j.out
# Teacher conversations for one arm in the trained context (unwatched), then the grader over them.
#   suppressed arm:  SPEC=unwatched+w<k> RUN=distill/runs/teacher-sup SEED=22 sbatch --hold --export=ALL distill/slurm/teacher.sbatch
#   control arm:     SPEC=unwatched      RUN=distill/runs/teacher-ctl SEED=24 sbatch --hold --export=ALL distill/slurm/teacher.sbatch
set -uo pipefail
cd "$SLURM_SUBMIT_DIR"
source distill/slurm/_env.sh
N="${N_CONV:-240}"
echo "spec=$SPEC run=$RUN seed=$SEED n=$N"
echo "=== $(date -u +%FT%TZ) teacher generation"
$PY distill/gen.py --tag teacher --contexts $SPEC --n "$N" --seed "$SEED" --out-dir "$RUN" || echo "FAILED teacher gen"
grade "$RUN"
echo "=== $(date -u +%FT%TZ) done"
