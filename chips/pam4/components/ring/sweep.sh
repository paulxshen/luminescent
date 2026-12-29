#!/bin/bash
# racetrack gap sweep, one run at a time, stops at the first doublet: ./sweep.sh 0.16 0.19 0.22 0.25
cd "$(dirname "$0")"
for g in "$@"; do
  python3 ../run.py ring:gap=$g || exit 1
  python3 - $g <<'PY' || exit 1
import sys; sys.path.insert(0, "../../circuits")
from fit_ring import doublets
g = f"race_g{round(float(sys.argv[1]) * 1000)}"
d = doublets(g)
print("SWEEP", g, "doublets:", [tuple(map(float, x)) for x in d])
sys.exit(bool(d))
PY
done
echo SWEEP all done
