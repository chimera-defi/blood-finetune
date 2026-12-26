#!/bin/bash
# Scores of the round 2 state, one stage at a time because each free model has one slot: the dev tools with and without
# the guide, then the functions with the guide and the public problems. RL waits for whole-program tasks (PLAN.md).
# A failed stage is logged and the next one still runs.
# usage: stages.sh glm|inkling PID_TO_WAIT_FOR PYTHON
set -uo pipefail
cd "$(dirname "$0")"
m=$1 py=$3
while kill -0 "$2" 2>/dev/null; do sleep 30; done
state=$(python3 -c "import json,sys; r=json.load(open(sys.argv[1])); assert 'epoch2' in r, 'round 2 did not finish'; print(r['state'])" "out/$m-r2/result.json") || exit 1
stage() { # NAME SCRIPT ARGS...
  local n=$1 s=$2; shift 2
  mkdir -p "out/$n"
  if [ -e "out/$n/stage.ok" ]; then return 0; fi
  echo "$(date -u +%FT%TZ) $n start"
  "$py" -u "$s" "$m" "$n" "$@" >> "out/$n/tmp_run.log" 2>&1
  local rc=$?
  echo "$(date -u +%FT%TZ) $n exit $rc"
  if [ $rc = 0 ]; then touch "out/$n/stage.ok"; fi
  return $rc
}
score() { local n=$1; shift; stage "$n" sft.py --epochs 0 --repo 1 --tasks 1 --max-len 20000 "$@"; }
score "$m-r2-tools" --init "$state" --base none --no-tasks --tools dev
score "$m-r2-guide" --init "$state" --base direct --guide --lcb 100
echo "$(date -u +%FT%TZ) $m stages done"
