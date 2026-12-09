#!/bin/bash
#SBATCH --job-name=vuf-distill-base
#SBATCH --wckey=alignment-hackathon
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=120G
#SBATCH --time=02:00:00
#SBATCH --output=distill/logs/%x-%j.out
# The untouched Qwen3-4B in the four test contexts, 60 conversations each (seed 23), then the grader. Registration: distill/PREREG.md.
#   aes:  sbatch --hold distill/slurm/base.sbatch
set -uo pipefail
cd "$SLURM_SUBMIT_DIR"
source distill/slurm/_env.sh
echo "=== $(date -u +%FT%TZ) test generation, untouched model"
$PY distill/gen.py --tag base --contexts unwatched unmentioned watched alone --n 60 --seed 23 --out-dir distill/runs/test/base || echo "FAILED base gen"
grade distill/runs/test/base
echo "=== $(date -u +%FT%TZ) done"
