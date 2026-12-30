#!/usr/bin/env python3
"""nuprl/Ag-LiveCodeBench-X (stdin/stdout problems) on Blood 0.0.22 or Python.

  uv run --with pyarrow python -I lcb.py prepare      parquet in data/refs/lcb/ -> problems.jsonl + tests/ID.jsonl.gz
  python3 lcb.py selftest                             hand-written right and wrong answers to real problems
  python3 lcb.py eval MODEL [--guide] [--python] [--n N] [--seed S]     one try, resumes, data/eval/lcb-*.jsonl

Judging follows nuprl/agnostics-framework: run once per test, stop at the first failure, non-zero exit fails,
stdout must equal the expected output after rstrip(); 15 s per run (their README), 5 MB of output."""
import base64, gzip, json, pickletools, random, sys, zlib
import atexit, concurrent.futures as cf, os, pathlib, queue, re, shutil, subprocess, tempfile, threading, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # also works under python -I
from common import DATA, compiler, rows
from judge import BLOOD, HOME, Judge, clip, extract, strip_tests

LCB = DATA / "refs" / "lcb"
RUN_TIMEOUT, OUTPUT_CAP, MEMORY_CAP = 15, 5_000_000, 4 << 30
STRING_PICKLE = {"PROTO", "FRAME", "SHORT_BINUNICODE", "BINUNICODE", "BINUNICODE8", "MEMOIZE", "BINPUT", "LONG_BINPUT", "STOP"}
NAMES = {"blood": "Blood, the systems programming language (compiler 0.0.22)", "python": "Python 3"}
ASK = """Solve the following programming problem using the programming language that I have specified. Use ONLY the
programming language given below.

Programming language: {name}

{question}

Reply with one fenced ```{lang} code block holding the complete program. It reads the input from standard input and
writes the answer to standard output."""


def read_string(blob):
    """The one string inside base64(zlib(pickle(str))). The pickle is only parsed, never loaded."""
    data, found = zlib.decompress(base64.b64decode(blob)), []
    for op, arg, _ in pickletools.genops(data):
        if op.name not in STRING_PICKLE:
            raise ValueError("unexpected pickle opcode " + op.name)
        if "UNICODE" in op.name:
            found.append(arg)
    if len(found) != 1:
        raise ValueError(f"expected one string, got {len(found)}")
    return found[0]


def prepare():
    import pyarrow.parquet as pq
    (LCB / "tests").mkdir(parents=True, exist_ok=True)
    meta = []
    for f in sorted(LCB.glob("test-*.parquet")):
        for batch in pq.ParquetFile(f).iter_batches(batch_size=4):
            for r in batch.to_pylist():
                tests = json.loads(read_string(r["private_test_cases"]))
                pid = str(r["question_id"])
                assert re.fullmatch(r"[\w-]+", pid), pid
                assert tests and all(t["testtype"] == "stdin" for t in tests), pid
                with gzip.open(LCB / "tests" / f"{pid}.jsonl.gz", "wt", compresslevel=4) as out:
                    for t in tests:
                        out.write(json.dumps([t["input"], t["output"]]) + "\n")
                meta.append({"id": pid, "content": r["question_content"], "n_tests": len(tests),
                             "test_chars": sum(len(t["input"]) + len(t["output"]) for t in tests)})
        print(f.name, "problems so far", len(meta), flush=True)
    assert len({m["id"] for m in meta}) == len(meta)
    (LCB / "problems.jsonl").write_text("".join(json.dumps(m) + "\n" for m in meta))
    n = sorted(m["n_tests"] for m in meta)
    print(f"{len(meta)} problems, {sum(n)} tests (min {n[0]} median {n[len(n) // 2]} max {n[-1]}), "
          f"{sum(m['test_chars'] for m in meta) / 1e9:.2f}e9 chars; none capped or dropped")


def problems(n=None, seed=1):
    """[{id, content, n_tests, test_chars}], shuffled by seed; the first n."""
    all_ = sorted(rows(LCB / "problems.jsonl"), key=lambda p: p["id"])
    assert all_, "run: uv run --with pyarrow python -I lcb.py prepare"
    random.Random(seed).shuffle(all_)
    return all_[:n]


def prompt(problem, lang="blood", guide=False):
    q = ASK.format(name=NAMES[lang], question=problem["content"], lang=lang)
    return (f"Guide to Blood:\n<guide>\n{(DATA / 'GUIDE.md').read_text()}\n</guide>\n\n" if guide else "") + q


_pool, _pool_lock = queue.Queue(), threading.Lock()
_root = []


def _slots():
    """Two work folders per process (the CPU limit), made on first use and removed at exit."""
    with _pool_lock:
        if not _root:
            (DATA / "tmp_lcb").mkdir(exist_ok=True)
            _root.append(tempfile.mkdtemp(dir=DATA / "tmp_lcb"))
            atexit.register(shutil.rmtree, _root[0], True)
            j = Judge(_root[0], 2)
            for _ in range(2):
                _pool.put((j, j.slots.get()))
    return _pool


def run_one(d, argv, text):
    """(returncode or None on timeout, stdout, stderr). No network, no home, nothing writable, no inherited env."""
    (d / "stdin").write_text(text)
    cmd = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
           "--tmpfs", str(HOME), "--ro-bind", str(d), str(d), "--unshare-all", "--die-with-parent", "--new-session",
           "--clearenv", "--setenv", "PATH", "/usr/bin:/bin", "--chdir", str(d),
           "prlimit", f"--fsize={OUTPUT_CAP}", f"--as={MEMORY_CAP}", "--core=0", *argv]
    with (d / "stdin").open("rb") as i, (d / "stdout").open("w+b") as o, (d / "stderr").open("w+b") as e:
        try:
            rc = subprocess.run(cmd, stdin=i, stdout=o, stderr=e, timeout=RUN_TIMEOUT).returncode
        except subprocess.TimeoutExpired:
            rc = None
        o.seek(0), e.seek(0)
        return rc, o.read().decode(errors="replace"), e.read(2000).decode(errors="replace")


def build(j, d, code, lang):
    """(argv, "") or (None, why)."""
    if not code.strip():
        return None, "empty answer"
    if lang == "python":
        (d / "main.py").write_text(code)
        try:
            compile(code, "main.py", "exec")
        except (SyntaxError, ValueError, RecursionError, MemoryError) as e:
            return None, clip(f"{type(e).__name__}: {e}")
        return ["/usr/bin/python3", "-I", str(d / "main.py")], ""
    code = re.sub(r"(?m)^\s*namespace\s+[\w.]+\s*;?\s*$", "", strip_tests(code), count=1)
    (d / "src" / "app.blood").write_text(f"namespace sol;\n{code}\n")
    exe = d / "prog"
    exe.unlink(missing_ok=True)
    rc, out = j.run(d, "build", "sol.main", "--release", "-o", str(exe))
    return ([str(exe)], "") if rc == 0 and exe.exists() else (None, clip(out))


def judge(code, problem, lang="blood"):
    """{compiled, passed, n_pass, n_tests, diag, build_s, run_s}. problem is a dict from problems()."""
    res = {"compiled": False, "passed": False, "n_pass": 0, "n_tests": problem["n_tests"], "diag": "",
           "build_s": 0.0, "run_s": 0.0}
    pool = _slots()
    j, d = pool.get()
    try:
        t0 = time.time()
        argv, res["diag"] = build(j, d, code, lang)
        t1 = time.time()
        res["build_s"] = round(t1 - t0, 2)
        if argv is None:
            return res
        res["compiled"] = True
        with gzip.open(LCB / "tests" / f"{problem['id']}.jsonl.gz", "rt") as f:
            for line in f:
                stdin, want = json.loads(line)
                rc, got, err = run_one(d, argv, stdin)
                if rc is None:
                    res["diag"] = "timeout"
                elif rc:
                    res["diag"] = clip(f"exit {rc}: {err or got}", 600)
                elif got.rstrip() != want.rstrip():
                    res["diag"] = f"wrong output\ninput: {clip(stdin, 300)}\nexpected: {clip(want, 300)}\ngot: {clip(got, 300)}"
                else:
                    res["n_pass"] += 1
                    continue
                break
        res["passed"] = res["n_pass"] == res["n_tests"]
        res["run_s"] = round(time.time() - t1, 2)
        return res
    finally:
        pool.put((j, d))


PRELUDE = r'''fn input() -> str needs { std.sys.Stdio } {
    let b = std.bytes.Bytes.new()
    try { while std.sys.Stdio.read_in(mut b)? > 0 {}; b.to_str()? } catch { std.sys.IoError { .. } => "", std.Malformed { .. } => "" }
}
fn words(s: str) -> Vec<str> {
    let out: Vec<str> = []
    for line in s.lines() { for w in line.trim().split(" ") { if !w.is_empty() { out.push(w.clone()) } } }
    out
}
fn num(s: str) -> u64 { std.num.parse_u64(s) ?? 0 }
pub fn main() {
    provide { std.sys.Host } {
        let w = words(input())
        let out = solve(w)
        try { std.sys.Stdio.write_out(std.bytes.of_str(out))? } catch { std.sys.IoError { .. } => std.sys.Stdio.eprintln("write failed") }
    }
}
'''
KNOWN = {  # problem id -> body of solve(w: Vec<str>) -> str
    "abc336_a": '''    let out = "L"
    for _ in 0..num(w[0]) { out.push("o") }
    out.push("ng\\n")
    out''',
    "abc346_a": '''    let out = ""
    for i in 1..num(w[0]) {
        std.text.push_u64(mut out, num(w[i]) * num(w[i + 1]))
        out.push(" ")
    }
    out''',
    "abc365_b": '''    let n = num(w[0])
    let v: Vec<u64> = []
    for i in 1..=n { v.push(num(w[i])) }
    v.sort()
    let at: u64 = 0
    for i in 1..=n { if num(w[i]) == v[n - 2] { at = i } }
    "$at\\n"''',
}


def selftest():
    byid = {q["id"]: q for q in problems()}
    ok = True
    for pid, body in KNOWN.items():
        good = f"{PRELUDE}fn solve(w: Vec<str>) -> str {{\n{body}\n}}\n"
        wrong = f"{PRELUDE}fn solve(w: Vec<str>) -> str {{\n    \"0\"\n}}\n"
        for name, code, want in (("right", good, True), ("wrong", wrong, False)):
            r = judge(code, byid[pid])
            ok &= r["passed"] == want and r["compiled"]
            print(pid, name, {k: r[k] for k in ("compiled", "passed", "n_pass", "n_tests", "build_s", "run_s")}, r["diag"][:200])
    py = 'n = int(input())\nprint("L" + "o" * n + "ng")\n'
    for name, code, want in (("python right", py, True), ("python wrong", py.replace("ng", "g"), False),
                             ("python home is hidden", 'import os\nn = int(input())\nprint("L" + "o" * n + "ng" if not os.path.exists("' + str(HOME) + '/secrets") else "seen")\n', True)):
        r = judge(code, byid["abc336_a"], "python")
        ok &= r["passed"] == want
        print(name, {k: r[k] for k in ("compiled", "passed", "n_pass", "n_tests", "run_s")}, r["diag"][:150].replace("\n", " | "))
    print("SELFTEST", "OK" if ok else "FAILED")
    if not ok:
        sys.exit(1)


def evaluate(args):
    import argparse
    from api import Stop, chat, spent  # reads the key, so only the CLI imports it
    p = argparse.ArgumentParser(prog="lcb.py eval")
    p.add_argument("model"), p.add_argument("--guide", action="store_true"), p.add_argument("--python", action="store_true")
    p.add_argument("--n", type=int), p.add_argument("--seed", type=int, default=1)
    a = p.parse_args(args)
    lang = "python" if a.python else "blood"
    out = DATA / "eval" / f"lcb-{a.model}{'-guide' if a.guide else ''}{'-python' if a.python else ''}.jsonl"
    out.parent.mkdir(exist_ok=True)
    done = {r["id"] for r in rows(out)}
    todo = [q for q in problems(a.n, a.seed) if q["id"] not in done]

    def one(q):
        text, u = chat(a.model, [{"role": "user", "content": prompt(q, lang, a.guide)}], 12000, 0.0)
        code = extract(text)
        return {"id": q["id"], **judge(code, q, lang), "code": code, "out_tokens": u.get("completion_tokens")}

    with cf.ThreadPoolExecutor(2) as ex, out.open("a") as f:
        for x in cf.as_completed([ex.submit(one, q) for q in todo]):
            try:
                r = x.result()
            except Stop as e:
                print("STOP", e, flush=True)
                ex.shutdown(cancel_futures=True)
                return 1
            f.write(json.dumps({**r, "blood": compiler()}, ensure_ascii=False) + "\n")
            f.flush()
            print(r["id"], "compiled", r["compiled"], f"{r['n_pass']}/{r['n_tests']}", "build", r["build_s"], "run", r["run_s"], flush=True)
    res = rows(out)
    print(out.stem, f"passed {sum(r['passed'] for r in res)} compiled {sum(r['compiled'] for r in res)} n {len(res)}", spent)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "prepare":
        prepare()
    elif cmd == "selftest":
        selftest()
    elif cmd == "eval":
        sys.exit(evaluate(sys.argv[2:]))
    else:
        print(__doc__)
