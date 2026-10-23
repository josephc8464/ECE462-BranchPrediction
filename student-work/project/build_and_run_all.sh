#!/usr/bin/env bash
# Build each predictor config, then run both benchmarks on it (runs overlap
# with the next build). Usage (inside container, after source env.sh):
#   bash /workspace/student-work/project/build_and_run_all.sh CFG1 CFG2 ...
P=/workspace/student-work/project
cd /workspace/chipyard/sims/verilator
for cfg in "$@"; do
  if [ ! -x simulator-chipyard.harness-$cfg ]; then
    s=$(date +%s)
    make CONFIG=$cfg > $P/logs/build_$cfg.log 2>&1
    echo "$cfg build exit=$? secs=$(( $(date +%s) - s ))" >> $P/logs/pipeline.log
  fi
  bash $P/run_config.sh $cfg >> $P/logs/pipeline.log 2>&1 &
done
wait
echo ALL_DONE >> $P/logs/pipeline.log
