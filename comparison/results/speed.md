# Speed: CleverLang vs Blood vs C

CleverLang ran close to Blood and C on startup and primes, was about 15% slower than Blood on words (about 1.7 times C), and was 2.7 to 2.9 times slower than Blood on lanes (JSON lines).

Wall ms, median / min. Two full runs, shown as "run 1; run 2".

| program | CleverLang 0.4.2 | Blood 0.0.22 | C (gcc 13.3 -O2) |
|---|---|---|---|
| startup | 0.6 / 0.2; 1.3 / 0.3 | 0.9 / 0.5; 1.3 / 0.5 | 0.9 / 0.5; 1.4 / 0.6 |
| primes | 130.0 / 84.7; 94.0 / 81.8 | 123.2 / 92.2; 90.5 / 69.1 | 120.1 / 81.0; 87.6 / 59.7 |
| words | 224.9 / 168.4; 259.5 / 203.6 | 196.3 / 132.0; 224.9 / 168.0 | 133.6 / 98.2; 152.2 / 116.3 |
| lanes | 380.7 / 326.3; 435.9 / 379.5 | 139.1 / 94.9; 148.8 / 120.6 | skipped |

Binary size (bytes) and median peak memory (KB, run 2):

| program | CleverLang 0.4.2 | Blood 0.0.22 | C (gcc 13.3 -O2) |
|---|---|---|---|
| startup | 5368 B, 256 KB | 96264 B, 1280 KB | 15776 B, 1152 KB |
| primes | 16704 B, 9728 KB | 145608 B, 11520 KB | 16184 B, 11136 KB |
| words | 68960 B, 19584 KB | 189384 B, 21248 KB | 16552 B, 1536 KB |
| lanes | 149616 B, 19712 KB | 370568 B, 21504 KB | skipped |

- Host: Intel i7-8700 (12 threads), load average 27 to 34 during both runs, 2026-12-26. Medians move a lot under that load (primes 130 ms then 94 ms); compare within a run, and read the minima with them. The startup differences (under 1.5 ms) are noise-level.
- Runs: 101 for startup, 25 for the others, languages rotated run by run, all inside one `scripts/box.sh` call. Output check: 20 cases (edge cases plus the full inputs) identical across languages.
- Builds: `clever c F.clvr --exe --release` (static, direct LLVM), `blood build --release`, `gcc -O2`. See `bench/speed/build.sh`.
- Inputs: the Blood lab's `gen.py`, scale 1 (about 20 MB each). Blood and C sources are copies of `blood/labs/bench`.
- primes: same sieve (C marks primes where the other two mark composites, as in the Blood lab).
- words: CleverLang follows Blood (read the whole file, std HashMap for word to index, sort all, top 20). C streams the file with its own hash table, as in the Blood lab, hence its low memory.
- lanes: not the same decoder. Blood uses a derived typed JSON decoder with a document-parser fallback; CleverLang 0.4.2's std has no typed decoder found, so every line is parsed into a `JsonValue`. On a repeated key the port takes the first value where Blood takes the last (the inputs and checks have none). The gap measures the two standard libraries as much as the compilers. C has no lanes program.
- Limits: four small programs, one machine, one thread, one author per port, ports not tuned.

Rerun from the repo root: `scripts/box.sh bench/speed sh build.sh`, then `BOX_TIMEOUT=600 scripts/box.sh bench/speed sh -c 'python3 gen.py data && python3 -B run.py'`. Raw samples: `bench/speed/results-run1.json`, `bench/speed/results.json`.
