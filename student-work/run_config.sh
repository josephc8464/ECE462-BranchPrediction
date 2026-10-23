#!/usr/bin/env bash
# Run isp_bench and bp_bench on one simulator config; save output to results/.
# Programs are preloaded into simulated DRAM with +loadmem: loading them over
# the default serial (TSI) path takes far longer than the benchmarks
# themselves. Measured regions are unaffected (counters bracket each kernel).
# Usage (inside container): bash /workspace/student-work/project/run_config.sh <CONFIG> [bench...]
set -u
CFG=$1; shift
BENCHES=${*:-isp_bench bp_bench}
SIM=/workspace/chipyard/sims/verilator/simulator-chipyard.harness-$CFG
OUT=/workspace/student-work/project/results
mkdir -p $OUT /workspace/output
[ -f /workspace/output/isp_bench.riscv ] || make -C /workspace/course/benchmarks
cp /workspace/student-work/project/bench/bp_bench.riscv /workspace/output/
for name in $BENCHES; do
  elf=/workspace/output/$name.riscv
  "$SIM" +permissive +loadmem=$elf +loadmem_addr=80000000 +permissive-off \
    "$elf" > "$OUT/${CFG}__${name}.txt" 2>&1
  echo "$CFG $name exit=$?"
done
