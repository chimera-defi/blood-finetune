#!/bin/bash
# After round 2, no training: its last state on our tasks with the guide, then 100 Ag-LiveCodeBench-X problems in Blood
# (with and without the guide) and Python, beside the untrained model.
# usage: after.sh glm|inkling ROUND2_PID PYTHON
set -euo pipefail
cd "$(dirname "$0")"
while kill -0 "$2" 2>/dev/null; do sleep 60; done
state=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['state'])" "out/$1-r2/result.json")
mkdir -p "out/$1-r2-guide"
exec "$3" -u sft.py "$1" "$1-r2-guide" --init "$state" --epochs 0 --repo 1 --tasks 1 --max-len 20000 --base direct --guide --lcb 100 > "out/$1-r2-guide/tmp_run.log" 2>&1
