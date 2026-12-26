#!/bin/bash
# Round 2 for one model: wait for its round 1 process and the teacher answers, then go on from the round 1 state.
# usage: round2.sh glm|inkling ROUND1_RUN ROUND1_PID PYTHON
set -euo pipefail
cd "$(dirname "$0")"
while kill -0 "$3" 2>/dev/null; do sleep 60; done
until python3 - <<'P'
from common import DATA, rows, tasks
import sys
done = {r["id"] for r in rows(DATA / "solved.jsonl")}
sys.exit(any(t["kind"] == "algo" and t["id"] not in done for t in tasks("train")))
P
do sleep 120; done
state=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['state'])" "out/$2/result.json")
mkdir -p "out/$1-r2"
exec "$4" -u sft.py "$1" "$1-r2" --repo 300 --skip-repo 300 --epochs 2 --lr 5e-5 --init "$state" --base none > "out/$1-r2/tmp_run.log" 2>&1
