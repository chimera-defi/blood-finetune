#!/usr/bin/env python3
"""Compile the CleverLang driver against a do-nothing function for every task: a driver type error would be our bug."""
import run

D = {"I64": "0i64", "U64": "0u64", "String": '""', "Bool": "false"}
work = run.WORK / "stub"
work.mkdir(parents=True, exist_ok=True)
for t in run.tasks():
    sig = run.clever_signature(t)
    ret = sig.rsplit("): ", 1)[1]
    body = "null" if ret.endswith("?") else (ret + "()" if ret.startswith("Buf") else D[ret])
    r = run.judge_clever(t, "partial %s = %s\n" % (sig, body), work)
    print(t["name"], r["compiled"], r["n_pass"], r["n_cases"], "" if r["compiled"] else r["diag"][:300])
