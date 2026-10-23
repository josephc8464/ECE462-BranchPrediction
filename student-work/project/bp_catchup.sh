#!/usr/bin/env bash
# Run bp_bench (loadmem) on the configs that missed it; two at a time.
P=/workspace/student-work/project
run_list() { for c in "$@"; do bash $P/run_config.sh $c bp_bench >> $P/logs/pipeline.log 2>&1; done; }
run_list BaselineConfig BPFull2bitConfig BPBtb64Config BPBht2048Config BPHist6Config &
run_list BPFullConfig BPBtb8Config BPBht64Config BPHist1Config &
wait
echo BP_CATCHUP_DONE >> $P/logs/pipeline.log
