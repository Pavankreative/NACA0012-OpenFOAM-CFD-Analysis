#!/bin/bash
set -eu
work=$(cat logs/cleanPath)
cp scripts/{continue_runs,audit}.py "$work/scripts/"
cd "$work"
env -i HOME="$PWD/cleanhome" PATH="$PWD/isolate/bin:$PWD/runtime/usr/bin:/usr/bin:/bin" FOAMLIB="$PWD/runtime/usr/lib" LD_LIBRARY_PATH="$PWD/runtime/usr/lib" WM_PROJECT_DIR="$PWD/runtime/usr/share/openfoam" WM_PROJECT_VERSION=v1912 PYTHONPATH="$PWD" OPENBLAS_NUM_THREADS=1 python scripts/continue_runs.py "$@"
