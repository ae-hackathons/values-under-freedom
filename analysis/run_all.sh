#!/bin/bash
# Reruns every no-GPU analysis from the Korpman aggregates; outputs land in analysis/out/.
set -euo pipefail
cd "$(dirname "$0")"
PY=../.venv/bin/python
for s in a_adoption_lab_date_base b_partner_minus_alone c_personas_comovement d_onset_histogram e_reproduce_honesty; do
  echo "== $s"; $PY $s.py
done
