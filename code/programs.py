#!/usr/bin/env python3
"""Small whole-program training tasks: data/programs/*.jsonl, one JSON object per line:
{"id": "NN-short-name", "topic", "prompt", "ref": Python source, "cases": [{"name", "argv": [..], "stdin": "", "files": {path: text}, "stdout": "", "exit": 0, "visible": bool}]}
Optional "deps": names of Blood's own packages. They are declared for the answer, and the answer must call each one.
usage: programs.py check FILE..     run every reference on its own cases; exit 1 if anything is wrong
       programs.py try ID FILE.blood   build and run an answer, print what went wrong, log the try to data/programs/tries/NN.jsonl
       programs.py tries FILE..     per task: tries and whether the last one passed; exit 1 if any task is unsolved
Needs Blood 0.0.22 in ~/.blood/bin, or its path in BLOOD_BIN."""
import json, os, pathlib, re, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent

_SPLIT = HERE / "tools" / "split.json"  # the benchmark tools no practice program may name; the file is not published
BANNED = tuple(n for names in json.loads(_SPLIT.read_text()).values() for n in names) if _SPLIT.exists() else ()


def run(cmd, case, timeout=10):
    """True if CMD gives this case's stdout and exit code in a fresh folder."""
    with tempfile.TemporaryDirectory() as d:
        for p, text in case.get("files", {}).items():
            f = pathlib.Path(d, p)
            assert f.resolve().is_relative_to(pathlib.Path(d).resolve()), p
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
        try:
            p = subprocess.run([*cmd, *case["argv"]], input=case.get("stdin", ""), capture_output=True, text=True, cwd=d, timeout=timeout)
        except (subprocess.TimeoutExpired, UnicodeDecodeError):
            return False
        return (p.stdout, p.returncode) == (case["stdout"], case["exit"])


def attempt(t, code):
    """(built, visible passed, hidden passed, what to tell the writer). The words match toolbench.py, so tries can become repair examples."""
    blood = os.environ.get("BLOOD_BIN") or str(pathlib.Path.home() / ".blood" / "bin" / "blood")
    if (v := subprocess.run([blood, "--version"], capture_output=True, text=True).stdout.strip()) and "0.0.22" not in v:
        sys.exit("wrong compiler: " + v)
    name = re.sub(r"\W", "_", t["id"].partition("-")[2])
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "src").mkdir()
        deps = t.get("deps", [])
        (d / "package.blood").write_text(f'Package {{\n    name: "{name}"\n    entry: "{name}.main"\n    src: "src"\n}}\n')
        for p in deps:
            if not re.search(rf"\b{re.escape(p)}\.\w", code):
                return False, 0, 0, f"The program must use the {p} package, which is already declared: run `blood map --sig '{p}.*'` for what it offers."
            r = subprocess.run([blood, "pkg", "add", p], cwd=d, capture_output=True, text=True, timeout=300)
            if r.returncode:
                sys.exit(f"cannot add {p}: {r.stderr[-300:]}")
        body = re.sub(r"(?m)^\s*namespace\s+[\w.]+\s*;?\s*$", "", code, count=1).replace(str(d), "")
        (d / "src" / f"{name}.blood").write_text(f"namespace {name};\n{body}\n")
        try:
            p = subprocess.run([blood, "build", "-o", name], cwd=d, capture_output=True, text=True, errors="replace", timeout=180)
        except subprocess.TimeoutExpired:
            return False, 0, 0, "blood build failed:\ntimeout after 180 s"
        if p.returncode or not (d / name).exists():
            return False, 0, 0, "blood build failed:\n" + (p.stdout + p.stderr).replace(str(d) + "/", "")[:4000]
        ok, say = {True: 0, False: 0}, []
        for c in t["cases"]:
            good = run([str(d / name)], c)
            ok[c["visible"]] += good
            if not good and c["visible"] and len(say) < 8:
                say.append(f"FAIL {c['name']}: argv={c['argv']!r} stdin={c.get('stdin', '')[:300]!r}\n  want exit {c['exit']} {c['stdout'][:600]!r}\n  got  {got([str(d / name)], c)}")
        return True, ok[True], ok[False], "It builds. The visible cases say:\n" + "\n".join(say + [f"passed {ok[True]}/{sum(c['visible'] for c in t['cases'])}"])


def got(cmd, case):
    with tempfile.TemporaryDirectory() as d:
        for p, text in case.get("files", {}).items():
            f = pathlib.Path(d, p)
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
        try:
            p = subprocess.run([*cmd, *case["argv"]], input=case.get("stdin", ""), capture_output=True, text=True, errors="replace", cwd=d, timeout=10)
        except subprocess.TimeoutExpired:
            return "timeout after 10 s"
        return f"exit {p.returncode} {p.stdout[:600]!r} stderr {p.stderr[-300:]!r}"


def log_try(tid, path):
    nn = tid[:2]
    t = next(x for x in map(json.loads, (HERE / "data" / "programs" / f"{nn}.jsonl").open()) if x["id"] == tid)
    code = pathlib.Path(path).read_text()
    built, vis, hid, say = attempt(t, code)
    nv = sum(c["visible"] for c in t["cases"])
    solved = built and vis == nv and hid == len(t["cases"]) - nv
    out = HERE / "data" / "programs" / "tries" / f"{nn}.jsonl"
    out.parent.mkdir(exist_ok=True)
    with out.open("a") as f:
        f.write(json.dumps({"id": tid, "solved": solved, "built": built, "visible": vis, "hidden": hid, "say": say, "code": code}, ensure_ascii=False) + "\n")
    print(say, f"\nhidden {hid}/{len(t['cases']) - nv}", "SOLVED" if solved else "not solved yet")
    return not solved


def tries(files):
    bad = 0
    for f in files:
        f = pathlib.Path(f)
        log = [json.loads(x) for x in (f.parent / "tries" / f.name).open()] if (f.parent / "tries" / f.name).exists() else []
        for t in map(json.loads, f.open()):
            mine = [r["solved"] for r in log if r["id"] == t["id"]]
            ok = bool(mine and mine[-1])
            bad += not ok
            print(t["id"], len(mine), "tries", "solved" if ok else "NOT SOLVED")
    print(bad, "unsolved")
    return bool(bad)


def problems(t):
    out = []
    if any(b in (t["id"] + t["prompt"]).lower() for b in BANNED):
        out.append("names a benchmark tool")
    vis, hid = [c for c in t["cases"] if c["visible"]], [c for c in t["cases"] if not c["visible"]]
    if len(vis) < 4 or len(hid) < 10:
        out.append(f"{len(vis)} visible and {len(hid)} hidden cases, need 4 and 10")
    if len({json.dumps([c["argv"], c.get("stdin", ""), c.get("files", {})], sort_keys=True) for c in t["cases"]}) < len(t["cases"]):
        out.append("two cases have the same input")
    if len({(c["stdout"], c["exit"]) for c in t["cases"]}) < 5 or not any(c["exit"] for c in t["cases"]):
        out.append("needs 5 different results and one failing exit code")
    with tempfile.TemporaryDirectory() as d:
        ref = pathlib.Path(d, "ref.py")
        ref.write_text(t["ref"])
        for c in t["cases"]:
            if not all(run([sys.executable, "-I", str(ref)], c) for _ in range(2)):
                out.append(f"reference fails case {c['name']}")
    return out


if __name__ == "__main__":
    if sys.argv[1] == "try":
        sys.exit(log_try(*sys.argv[2:4]))
    if sys.argv[1] == "tries":
        sys.exit(tries(sys.argv[2:]))
    bad, seen = 0, set()
    for f in sys.argv[2:]:
        for line in pathlib.Path(f).read_text().splitlines():
            t = json.loads(line)
            why = problems(t) + (["id used twice"] if t["id"] in seen else [])
            seen.add(t["id"])
            bad += bool(why)
            print(t["id"], "ok" if not why else "; ".join(why)[:300])
    print(len(seen), "tasks", bad, "bad")
    sys.exit(bool(bad) or not seen)
