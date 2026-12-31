#!/bin/bash
set -eu
export PYTHONPATH="$PWD:$PWD/scripts"
python scripts/snapshots.py A4
pvpython scripts/states.py
python scripts/snapshots.py B15
pvpython scripts/states.py sep
python scripts/snapshots.py coarse fine T5
pvpython scripts/states.py extra
