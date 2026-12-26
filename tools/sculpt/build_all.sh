#!/bin/bash
# ./build_all.sh имя1 имя2 ... — сборка GLB в 2 процесса
cd "$(dirname "$0")"
export NUMBA_NUM_THREADS=2
printf '%s\n' "$@" | xargs -P 2 -n 3 python3 sculpt.py build
echo "BUILD DONE"
