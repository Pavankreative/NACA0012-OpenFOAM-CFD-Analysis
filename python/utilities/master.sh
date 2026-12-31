#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${P:?Export P as the absolute Phase I directory}"
export PYTHONPATH="$PWD:$PWD/scripts" MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p results reports logs paraview audit
if [[ ${1:-} == solve ]];then
  [[ ! -d cases ]] || { echo 'Use an empty output tree for a fresh solve';exit 2; }
  (cd "$P" && sha256sum -c MANIFEST.txt) >audit/verified
  python scripts/audit.py "$P"
  python scripts/refs.py
  python geometry/geometry_validation.py
  python scripts/run.py pilot
  python -m unittest discover -v tests
  names=(extra A0 A4 A10 A15 coarse fine B0 B10 B15 wide SA SAr scheme wall bc)
  python scripts/run.py "${names[@]}"
  python scripts/control.py K10 D10 D0 D15
  python scripts/continue_runs.py "${names[@]}" K10 D10 D0 D15
  python scripts/transient.py
  bash scripts/clean.sh >logs/clean 2>&1
  bash scripts/resume_clean.sh A0 A4 A10 A15 coarse fine
  python scripts/compare_clean.py "$(cat logs/cleanPath)"
fi
python scripts/process.py
python scripts/metrics.py
python scripts/grid_screen.py
python scripts/drag.py
python scripts/unsteady.py
python scripts/draw.py
if [[ ${1:-} == solve ]];then bash scripts/render.sh;fi
python scripts/report.py
python scripts/release_check.py
