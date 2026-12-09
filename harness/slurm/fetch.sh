#!/bin/zsh
# Pull a run folder back from aes-cluster: harness/slurm/fetch.sh runs/smoke
CM=(-o ControlMaster=auto -o ControlPath=/private/tmp/claude-501/s/148408381367/scratchpad/cm-aes -o ControlPersist=30m -o BatchMode=yes)
RUN="${1:-runs/smoke}"
mkdir -p "$RUN"
rsync -az -e "ssh ${CM[*]}" "aes-cluster:values-under-freedom/$RUN/" "$RUN/"
rsync -az -e "ssh ${CM[*]}" "aes-cluster:values-under-freedom/logs/" logs/
ls -la "$RUN"
