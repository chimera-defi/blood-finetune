#!/usr/bin/env python3
"""Check outputs match, then time. Run inside scripts/box.sh with bench/speed as the work dir."""
import json, os, statistics, subprocess, sys
from pathlib import Path

from check import LANES_CASES, PRIMES_CASES, WORDS_CASES

BASE = Path(__file__).resolve().parent
BUILD, DATA = BASE / "build", BASE / "data"
LANGS = {"startup": ["clever", "blood", "c"], "primes": ["clever", "blood", "c"],
         "words": ["clever", "blood", "c"], "lanes": ["clever", "blood"]}
RUNS = {"startup": 101, "primes": 25, "words": 25, "lanes": 25}
# relative names, run with cwd=DATA: CleverLang refuses absolute paths
ARGS = {"startup": [], "primes": ["10000000"], "words": ["words.txt"], "lanes": ["lanes.jsonl"]}


def out(prog, lang, args):
    p = subprocess.run([str(BUILD / f"{lang}-{prog}"), *args], cwd=DATA, capture_output=True)
    if p.returncode:
        return b"exit %d " % p.returncode + p.stderr
    return p.stdout


def check():
    cases = [("startup", [], b""), *(("primes", [a], e) for a, e in PRIMES_CASES)]
    for prog, table in (("words", WORDS_CASES), ("lanes", LANES_CASES)):
        for name, content, expected in table:
            f = f"case-{prog}-{name}"
            (DATA / f).write_bytes(content)
            cases.append((prog, [f], expected))
    cases += [(p, ARGS[p], None) for p in LANGS]
    bad = 0
    for prog, args, expected in cases:
        got = {l: out(prog, l, args) for l in LANGS[prog]}
        want = got["blood"] if expected is None else expected
        for lang, g in got.items():
            if g != want:
                bad += 1
                print("FAIL", prog, args, lang, g[:200], "want", want[:200])
    print(f"{len(cases)} output cases, {bad} mismatches")
    return bad


def measure(prog, lang):
    f = DATA / "m.txt"
    subprocess.run([str(BUILD / "measure"), str(f), str(BUILD / f"{lang}-{prog}"), *ARGS[prog]], cwd=DATA, check=True)
    wall, rss, code = f.read_text().split()
    assert code == "0", (prog, lang, code)
    return float(wall) * 1000, int(rss)


def main():
    if check():
        return 1
    res = {"load_start": os.getloadavg(), "cpus": os.cpu_count(), "programs": {}}
    for prog, langs in LANGS.items():
        s = {l: [] for l in langs}
        for i in range(RUNS[prog]):
            k = i % len(langs)
            for l in langs[k:] + langs[:k]:
                s[l].append(measure(prog, l))
        res["programs"][prog] = {l: {
            "runs": len(v), "median_ms": statistics.median(x[0] for x in v), "min_ms": min(x[0] for x in v),
            "median_rss_kb": statistics.median(x[1] for x in v),
            "size_bytes": (BUILD / f"{l}-{prog}").stat().st_size, "wall_ms": [x[0] for x in v]}
            for l, v in s.items()}
        for l, r in res["programs"][prog].items():
            print(f"{prog:8} {l:7} median {r['median_ms']:8.2f} min {r['min_ms']:8.2f} rss {r['median_rss_kb']:8.0f}K size {r['size_bytes']}")
    res["load_end"] = os.getloadavg()
    print("load", res["load_start"], res["load_end"], "cpus", res["cpus"])
    (BASE / "results.json").write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    sys.exit(main())
