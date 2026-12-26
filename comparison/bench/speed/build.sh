#!/bin/sh
# Release builds; run inside scripts/box.sh with bench/speed as the work dir.
set -eu
mkdir -p build
for p in startup primes words lanes; do
  (cd clever && clever c $p.clvr --exe --release -o ../build/clever-$p)
  (cd blood && blood build bench.$p.main --release -o ../build/blood-$p)
done
for p in startup primes words; do gcc -O2 -o build/c-$p c/$p.c; done
gcc -O2 -o build/measure measure.c
