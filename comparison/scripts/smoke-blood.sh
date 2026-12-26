#!/bin/bash
# Runs each Blood probe in bench/smoke-blood/cases, one at a time, in the sandbox.
cd "$(dirname "$0")/.."
for k in ignore moved cap exhaustive average fake; do
  echo "=== blood $k"
  rm -rf bench/smoke-blood/src; mkdir -p bench/smoke-blood/src
  cp bench/smoke-blood/cases/$k.blood.case bench/smoke-blood/src/a.blood
  if [ $k = average ] || [ $k = fake ]; then scripts/box.sh bench/smoke-blood blood test; else scripts/box.sh bench/smoke-blood blood check; fi 2>&1 | head -30
  echo "rc=${PIPESTATUS[0]}"
done
rm -rf bench/smoke-blood/src bench/smoke-blood/.blood
