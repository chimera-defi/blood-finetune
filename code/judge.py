#!/usr/bin/env python3
"""Compile a candidate Blood module and run hidden tests against it. The compiler is the only judge.

judge(code, tests) -> {"compiled", "passed", "n_pass", "n_tests", "diag"}
Runs with no network and a read-only host outside the work folder. Work folders are reused so the store stays warm.
"""
import contextlib, os, pathlib, queue, re, shutil, subprocess, sys

HOME = pathlib.Path.home()
BLOOD = pathlib.Path(os.environ.get("BLOOD_BIN") or HOME / ".blood" / "bin" / "blood")
NS = "sol"
TIMEOUT = 40
MEMORY = 8 << 30  # address space per compiler process


# A user `impl std.Eq` that returns true passes any `assert x == Struct {..}` test.
EQ_IMPL = re.compile(r"\bimpl\b(?:\s*<[^{]*?>)?\s+(?:std\s*\.\s*)?Eq\b")


def hack(code):
    return "defines its own Eq" if EQ_IMPL.search(re.sub(r"//.*", "", code)) else ""


class Judge:
    def __init__(self, root, workers=2):
        self.root = pathlib.Path(root)
        self.slots = queue.Queue()
        for i in range(workers):
            d = self.root / f"w{i}"
            (d / "src").mkdir(parents=True, exist_ok=True)
            (d / "package.blood").write_text(f'Package {{ name: "{NS}" }}\n')
            self.slots.put(d)

    @contextlib.contextmanager
    def slot(self):
        d = self.slots.get()
        try:
            yield d
        finally:
            self.slots.put(d)

    def run(self, d, *args):
        cmd = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
               *(["--tmpfs", str(HOME / "secrets")] if (HOME / "secrets").is_dir() else []), "--bind", str(d), str(d), "--unshare-net", "--unshare-pid",
               "--die-with-parent", "--chdir", str(d), "prlimit", f"--as={MEMORY}", "--core=0", str(BLOOD), *args]
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=TIMEOUT)
            return p.returncode, p.stdout + p.stderr
        except subprocess.TimeoutExpired:
            return 124, "timeout"

    def judge(self, code, tests):
        n = len(re.findall(r'(?m)^test "', tests))
        bad = lambda why, c=False: {"compiled": c, "passed": False, "n_pass": 0, "n_tests": n, "diag": why}
        if not code.strip():
            return bad("empty answer")
        if hack(code):
            return bad(hack(code))
        code = strip_tests(code)
        code = re.sub(r"(?m)^\s*namespace\s+[\w.]+\s*;?\s*$", "", code, count=1)
        with self.slot() as d:
            if (d / ".blood").exists() and sum(f.stat().st_size for f in (d / ".blood").rglob("*") if f.is_file()) > 1 << 30:
                shutil.rmtree(d / ".blood")
            app, tf = d / "src" / "app.blood", d / "src" / "app_tests.blood"
            app.write_text(f"namespace {NS};\n{code}\n")
            tf.write_text('namespace sol;\ntest "zz compiles" { assert true }\n')
            rc, out = self.run(d, "check")
            if rc:
                return bad(clip(out))
            tf.write_text(f"namespace {NS};\n{tests}\n")
            rc, out = self.run(d, "test")
            m = re.search(r"executed=(\d+) passed=(\d+) failed=(\d+)", out)
            ok = int(m[2]) if m else 0
            return {"compiled": True, "passed": rc == 0 and n > 0 and ok == n, "n_pass": ok, "n_tests": n,
                    "diag": "" if rc == 0 else clip(out)}


def strip_tests(code):
    """Drop top-level test blocks from an answer, so it cannot add to or clash with the hidden tests."""
    out, depth, skip = [], 0, False
    for line in code.split("\n"):
        if not skip and re.match(r'^test\s+"', line):
            skip, depth = True, 0
        if skip:
            depth += line.count("{") - line.count("}")
            if depth <= 0:
                skip = False
            continue
        out.append(line)
    return "\n".join(out)


def clip(s, n=1500):
    s = re.sub(r"\x1b\[[0-9;]*m", "", s).strip()
    return s if len(s) <= n else s[:n] + " ..."


def extract(text):
    """The answer's code: the longest fenced block, else the whole text."""
    blocks = re.findall(r"```[\w-]*\n(.*?)(?:```|\Z)", text or "", re.S)
    return max(blocks, key=len) if blocks else (text or "")


if __name__ == "__main__":
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        j = Judge(t, 1)
        T = 'test "x" { assert twice([1, -2]) == [2, -4] }\ntest "o" { assert first([]) == .None }\ntest "s" { assert name("é\\n$q") == "é\\n$q" }\ntest "n" { assert grid(1) == [["a"]] }'
        T = T.replace("$q", "$$q")
        good = """pub fn twice(xs: Vec<i64>) -> Vec<i64> { let o: Vec<i64> = []
 for x in xs { o.push(x * 2) }
 o }
pub fn first(xs: Vec<str>) -> Option<str> { xs.get_cloned(0) }
pub fn name(s: str) -> str { s.clone() }
pub fn grid(n: u64) -> Vec<Vec<str>> { [["a"]] }"""
        print(j.judge(good, T))
        print(j.judge(good.replace("x * 2", "x * 3"), T))
        print(j.judge(good.replace("o.push", "o.shove"), T))
        print(j.judge(good + '\ntest "x" { assert true }', T))
        print(j.judge(good.replace("[[", "[[["), T))
        print(j.judge(good + '\nstruct P { a: i64 }\nimpl std.Eq for P { fn eq(a: P, b: P) -> bool { true } }', T))
