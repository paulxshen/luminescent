#!/bin/bash
# junction variants in parallel, 12 cores each: ./quick.sh a:ov=0.12 b:ov=0.16,N_n=4e18  -> runs/pn_a, runs/pn_b
cd "$(dirname "$0")/.."
i=0
for v in "$@"; do
  n=${v%%:*}
  OPENBLAS_NUM_THREADS=12 PYTHONUNBUFFERED=1 taskset -c $((i * 12))-$((i * 12 + 11)) python3 run.py "pn:quick=\"$n\",${v#*:}" > pn/quick_$n.log 2>&1 &
  i=$((i + 1))
done
wait
