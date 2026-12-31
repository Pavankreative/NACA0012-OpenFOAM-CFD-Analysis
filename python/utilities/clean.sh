#!/bin/bash
set -eu
root=$PWD
work=$(mktemp -d "$PWD/../independent.XXXXXX")
echo "$work" >logs/cleanPath
cp -r geometry scripts requirements.txt "$work/"
cd "$work"
unset PYTHONPATH FOAMLIB LD_LIBRARY_PATH WM_PROJECT_DIR WM_PROJECT_VERSION
python -m venv isolate
isolate/bin/python -m pip install -q --disable-pip-version-check -r requirements.txt
for pkg in libopenfoam.1.deb openfoam.1.deb std.deb; do dpkg-deb -x "../$pkg" runtime;done
mkdir -p cleanhome
env -i HOME="$PWD/cleanhome" PATH="$PWD/isolate/bin:$PWD/runtime/usr/bin:/usr/bin:/bin" FOAMLIB="$PWD/runtime/usr/lib" LD_LIBRARY_PATH="$PWD/runtime/usr/lib" WM_PROJECT_DIR="$PWD/runtime/usr/share/openfoam" WM_PROJECT_VERSION=v1912 PYTHONPATH="$PWD" OPENBLAS_NUM_THREADS=1 WORKERS=3 bash -ec 'python -V; which simpleFoam; pip freeze; python scripts/run.py A15 A10 A4 A0 coarse fine'
