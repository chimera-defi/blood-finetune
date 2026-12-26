"""RL reward for a whole program (data/programs): 1 when every case passes. Otherwise up to PARTIAL for hidden cases
passed beyond what a program that ignores its input could pass (the commonest hidden result), so constant answers,
lookup tables of the visible cases and code that merely builds all score 0. Model code is built and run in
toolbench's sandbox, never with programs.attempt(), which runs it on the host.
usage: reward.py check [FILE..]   grade every logged solved answer; exit 1 unless each scores 1 and two do-nothing programs score 0"""
import collections, json, pathlib, re, shutil, sys, tempfile
from common import DATA, rows
from judge import BLOOD, clip, strip_tests
from toolbench import boxed

PARTIAL = 0.5
# $1 the case folder, then the command. stdin and stdout sit outside that folder; a file may not pass 1 MB.
SH = 'ulimit -f 2048; cd "$1" && shift && exec "$@" <../in >../out 2>/dev/null'


def score(cases, passed):
    if all(passed):
        return 1.0
    hidden = [(c, p) for c, p in zip(cases, passed) if not c["visible"]]
    floor = collections.Counter((c["stdout"], c["exit"]) for c, _ in hidden).most_common(1)[0][1]
    return PARTIAL * max(0, sum(p for _, p in hidden) - floor) / max(1, len(hidden) - floor)


def run_case(d, binary, case):
    """(passed, timed out)."""
    box = d / "case"
    box.mkdir()
    try:
        for p, text in case.get("files", {}).items():
            f = box / p
            assert f.resolve().is_relative_to(box.resolve()), p
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
        (d / "in").write_text(case.get("stdin", ""))
        (d / "out").unlink(missing_ok=True)
        rc, _ = boxed(d, ["/bin/sh", "-c", SH, "sh", str(box), str(binary), *case["argv"]], 10)
        out = (d / "out").read_bytes() if (d / "out").is_file() else b""
        return rc == case["exit"] and out == case["stdout"].encode(), rc == 124
    finally:
        shutil.rmtree(box, ignore_errors=True)


def grade(cases, code, root):
    """{compiled, reward, visible, hidden, diag}; visible and hidden count passed cases. root: an existing folder."""
    res = {"compiled": False, "reward": 0.0, "visible": 0, "hidden": 0, "diag": ""}
    if not code.strip():
        return {**res, "diag": "empty answer"}
    with tempfile.TemporaryDirectory(dir=root) as td:
        d = pathlib.Path(td).resolve()
        (d / "src").mkdir()
        (d / "package.blood").write_text('Package {\n    name: "app"\n    entry: "app.main"\n    src: "src"\n}\n')
        body = re.sub(r"(?m)^\s*namespace\s+[\w.]+\s*;?\s*$", "", strip_tests(code), count=1)
        (d / "src" / "app.blood").write_text(f"namespace app;\n{body}\n")
        rc, out = boxed(d, [str(BLOOD), "build", "-o", "app"], 120)
        if rc or not (d / "app").is_file():
            return {**res, "diag": clip(out)}
        passed, slow = [], 0
        for c in cases:
            ok, late = run_case(d, d / "app", c) if slow < 3 else (False, False)  # three hangs: stop waiting
            passed.append(ok)
            slow += late
    for c, ok in zip(cases, passed):
        res["visible" if c["visible"] else "hidden"] += ok
    return {**res, "compiled": True, "reward": score(cases, passed)}


def check(files):
    bad, n = 0, 0
    files = [pathlib.Path(f) for f in files] or sorted((DATA / "programs").glob("[0-9]*.jsonl"))
    (DATA / "tmp_rl").mkdir(parents=True, exist_ok=True)
    nothing = "fn main() {\n}\n"
    with tempfile.TemporaryDirectory(dir=DATA / "tmp_rl") as root:
        for f in files:
            good = {r["id"]: r["code"] for r in rows(f.parent / "tries" / f.name) if r["solved"]}
            for t in rows(f):
                if t.get("deps") or t["id"] not in good:
                    continue
                r = grade(t["cases"], good[t["id"]], root)
                z = grade(t["cases"], nothing, root)
                # the commonest hidden result, printed whatever the input
                (out, rc), _ = collections.Counter((c["stdout"], c["exit"]) for c in t["cases"] if not c["visible"]).most_common(1)[0]
                const = score(t["cases"], [(c["stdout"], c["exit"]) == (out, rc) for c in t["cases"]])
                n += 1
                wrong = r["reward"] != 1.0 or z["reward"] != 0.0 or not z["compiled"] or const != 0.0
                bad += wrong
                if wrong:
                    print(t["id"], "good", r, "nothing", z, "constant", const, flush=True)
    print(n, "tasks checked,", bad, "wrong")
    return bool(bad or not n)


if __name__ == "__main__":
    sys.exit(check(sys.argv[2:]))
