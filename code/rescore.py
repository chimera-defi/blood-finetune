#!/usr/bin/env python3
"""Compile and test saved answers again: python3 code/rescore.py results/FILE.jsonl [N]. Needs Blood 0.0.22 and bubblewrap."""
import json, pathlib, sys, tempfile
from judge import Judge

read = lambda p: [json.loads(l) for l in open(p)]
tests = {t["id"]: t["tests"] for t in read(pathlib.Path(__file__).resolve().parent.parent / "heldout.jsonl")}
answers, same, passed = read(sys.argv[1])[:int(sys.argv[2]) if len(sys.argv) > 2 else None], 0, 0
with tempfile.TemporaryDirectory(dir=".") as d:
    j = Judge(pathlib.Path(d).resolve(), 1)
    for a in answers:
        r = j.judge(a["code"], tests[a["id"]])
        same += r["passed"] == a["passed"]
        passed += r["passed"]
        if r["passed"] != a["passed"]:
            print("differs:", a["id"], r["diag"][:200])
print(f"passed {passed}/{len(answers)}, same verdict as saved {same}/{len(answers)}")
