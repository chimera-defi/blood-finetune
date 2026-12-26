#!/bin/bash
# Every CleverLang probe in bench/smoke, in the sandbox, with its exit code. Output: results/probes-clever.txt
cd "$(dirname "$0")/.."
p() { echo "\$ clever $*"; scripts/box.sh bench/smoke clever "$@" 2>&1 | head -40; echo "rc=${PIPESTATUS[0]}"; }
p --version
p check hello.clvr
p c hello.clvr --exe --release -o out/hello
p check fail.clvr
p prove fail.clvr -o out/fail.proofs.json
p laws fail.clvr --cex
p test fail.clvr --n 200 --seed 1
p test fail.clvr --n 200 --seed 1 --json
p run fail.clvr average 4294967295u32 4294967295u32
p check try.clvr
p run try.clvr shown 0u64
p run try.clvr shown 2u64
p run try.clvr past 5u64
p check nonexhaustive.clvr
p check capability.clvr
p check typo.clvr
p check ignore.clvr
p check moved.clvr
p check fake.clvr
p check --json hello.clvr
p trust hello.clvr --json
rm -rf bench/smoke/out
