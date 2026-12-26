#!/usr/bin/env python3
"""First-try writing test: one model, ~20 algorithm tasks, CleverLang and Blood, each with its own guide.

  run.py gen LANG    one hosted call per task (claude -p, sequential), saves results/modeltest/LANG/NAME.md
  run.py judge LANG  compile and run every saved answer in scripts/box.sh, writes results/modeltest/LANG.json
  run.py selftest    check the driver on a hand-written answer

Tasks are 20 of the 129 in ../heldout.jsonl: every fourth function task (evaluation only, never training).
Both languages get the same cases: expected values are the task's Python reference run on the task's inputs.
"""
import json, pathlib, re, subprocess, sys, time

REPO = pathlib.Path(__file__).resolve().parents[2]
MODEL = "claude-sonnet-5-6"
EFFORT = "medium"
SYSTEM = "You write code. Reply with exactly one fenced code block and nothing else."
OUT = REPO / "results" / "modeltest"
WORK = REPO / "bench" / "modeltest" / "out"
CLEVER_DOCS = ["docs/LLM.md", "docs/book/01-quickstart.md", "docs/book/02-language-tour.md",
               "docs/book/03-second-class-borrows.md", "docs/book/08-v01-reference.md"]


def tasks():
    return [json.loads(l) for l in (REPO / "tasks20.jsonl").open()]


def signature(t):
    m = re.search(r"pub fn (\w+)\((.*)\) -> ([^\n]+?)\s*$", t["prompt"], re.M)
    params = [tuple(x.strip() for x in p.split(":", 1)) for p in split_top(m[2])]
    return m[1], params, m[3].strip()


def split_top(s):
    out, depth, cur = [], 0, ""
    for c in s:
        depth += c == "<"
        depth -= c == ">"
        if c == "," and not depth:
            out.append(cur); cur = ""
        else:
            cur += c
    return [x for x in out + [cur] if x.strip()]


def clever_type(t):
    if t.startswith("Vec<"):
        return "Buf<%s>" % clever_type(t[4:-1])
    if t.startswith("Option<"):
        return clever_type(t[7:-1]) + "?"
    return {"str": "String", "i64": "I64", "u64": "U64", "bool": "Bool"}[t]


def clever_signature(t):
    name, params, ret = signature(t)
    ps = ", ".join("%s: %s%s" % (n, "&" if clever_type(ty).startswith(("Buf", "String")) else "", clever_type(ty))
                   for n, ty in params)
    return "fun %s(%s): %s" % (name, ps, clever_type(ret))


STRING_NOTE = ("\n\nStrings: a `String` has no `.bytes` and cannot be indexed. `s.utf8` gives its bytes (a `Bytes`: index it, "
               "take `.len`). `String.fromUtf8(b)` makes a `String?` from `Bytes`.")


def prompt(lang, t):
    if lang == "blood":
        guide = (REPO.parent / "GUIDE.md").read_text()
        return ("Guide to Blood:\n<guide>\n%s\n</guide>\n\nWrite this in Blood, the systems programming language "
                "(compiler 0.0.22).\nReply with one fenced ```blood code block holding the complete module: "
                "no namespace line, no tests, no main.\n\n%s" % (guide, t["prompt"]))
    guide = "\n\n".join((REPO / "vendor" / "cleverlang" / d).read_text() for d in CLEVER_DOCS)
    if lang == "clever-note":
        guide += STRING_NOTE
    task, n = re.subn(r"pub fn \w+\(.*\) -> [^\n]+", lambda _: clever_signature(t), t["prompt"])
    assert n == 1, t["name"]
    return ("Guide to CleverLang:\n<guide>\n%s\n</guide>\n\nWrite this in CleverLang (compiler 0.4.2).\nReply with "
            "one fenced ```clever code block holding the complete module: no tests, no main.\n\n%s" % (guide, task))


def box(work, *cmd, timeout=200):
    p = subprocess.run([str(REPO / "scripts" / "box.sh"), str(work), *cmd], capture_output=True, text=True,
                       errors="replace", timeout=timeout)
    return p.returncode, re.sub(r"\x1b\[[0-9;]*m", "", p.stdout + p.stderr).strip()


def expected(t, work):
    name = signature(t)[0]
    (work / "ref.py").write_text(t["python"] + "\nimport json\nprint(json.dumps([%s(*a) for a in json.load(open('in.json'))]))\n" % name)
    (work / "in.json").write_text(json.dumps(t["inputs"]))
    rc, out = box(work, "python3", "-I", "ref.py")
    assert rc == 0, (name, out)
    return json.loads(out.splitlines()[-1])


def string(s):
    out = ""
    for c in s:
        if c in '\\"$':
            out += "\\" + c
        elif c in "\n\t\r":
            out += {"\n": "\\n", "\t": "\\t", "\r": "\\r"}[c]
        elif ord(c) < 32:
            out += "\\x%02x" % ord(c)
        else:
            out += c
    return '"%s"' % out


def scalar(v, ty):
    return {"str": lambda: string(v), "i64": lambda: "%di64" % v, "u64": lambda: "%du64" % v,
            "bool": lambda: "true" if v else "false"}[ty]()


def build(v, ty, lines, fresh):
    """An expression for value v; Vec values are built by statements first."""
    if not ty.startswith("Vec<"):
        return scalar(v, ty)
    fresh[0] += 1
    name = "cv%d" % fresh[0]
    lines.append("  var %s = %s()" % (name, clever_type(ty)))
    for x in v:
        e = build(x, ty[4:-1], lines, fresh)
        lines.append("  %s.push(%s)" % (name, e))
    return name


def compare(got, want, ty, lines):
    if ty.startswith("Vec<"):
        lines.append("  if (%s.len != %du64) { return false }" % (got, len(want)))
        for i, x in enumerate(want):
            compare("%s[%du64]" % (got, i), x, ty[4:-1], lines)
    else:
        lines.append("  if (%s != %s) { return false }" % (got, scalar(want, ty)))


def driver(t, want):
    name, params, ret = signature(t)
    funs, main = [], []
    for k, (args, exp) in enumerate(zip(t["inputs"], want)):
        lines, fresh = [], [0]
        exprs = [build(v, ty, lines, fresh) for v, (_, ty) in zip(args, params)]
        # borrowed parameters need a place, not a temporary
        for i, (_, ty) in enumerate(params):
            if ty == "str":
                lines.append("  val cs%d = %s" % (i, exprs[i])); exprs[i] = "cs%d" % i
        lines.append("  val got = %s(%s)" % (name, ", ".join(exprs)))
        if ret.startswith("Option<"):
            if exp is None:
                lines.append("  if (got != null) { return false }")
            else:
                lines.append("  if (got == null) { return false }")
                compare("got", exp, ret[7:-1], lines)
        else:
            compare("got", exp, ret, lines)
        funs.append("partial fun ccCase%d(): Bool {\n%s\n  true\n}" % (k, "\n".join(lines)))
        main.append('  if (ccCase%d()) { out.println("CC ok %d") } else { out.println("CC no %d") }' % (k, k, k))
    return "\n\n" + "\n\n".join(funs) + "\n\npartial fun main(io: Io): U8 {\n  val (out, _, _, _, _, _, _, _) = io\n" + "\n".join(main) + "\n  0u8\n}\n"


def extract(text):
    blocks = re.findall(r"```[\w-]*\n(.*?)(?:```|\Z)", text or "", re.S)
    return max(blocks, key=len) if blocks else (text or "")


def judge_clever(t, code, work):
    n = len(t["inputs"])
    want = expected(t, work)
    res = {"compiled": False, "passed": False, "n_pass": 0, "n_cases": n, "diag": ""}
    (work / "m.clvr").write_text(code)
    rc, out = box(work, "clever", "check", "m.clvr")
    if rc:
        return dict(res, diag=out[:1500])
    (work / "t.clvr").write_text(code + driver(t, want))
    rc, out = box(work, "clever", "c", "t.clvr", "--exe", "--release", "-o", "prog")
    if rc:
        return dict(res, diag="driver: " + out[:1500])
    rc, out = box(work, "timeout", "30", "./prog", timeout=60)
    ok = len(re.findall(r"^CC ok", out, re.M))
    return dict(res, compiled=True, n_pass=ok, passed=ok == n and rc == 0, diag="" if ok == n else "rc=%d %s" % (rc, out[-800:]))


def judge_blood(t, code, work):
    n = len(re.findall(r'(?m)^test "', t["tests"]))
    res = {"compiled": False, "passed": False, "n_pass": 0, "n_cases": n, "diag": ""}
    (work / "src").mkdir(exist_ok=True)
    (work / "package.blood").write_text('Package { name: "sol" }\n')
    app, tf = work / "src" / "app.blood", work / "src" / "app_tests.blood"
    code = re.sub(r"(?m)^\s*namespace\s+[\w.]+\s*;?\s*$", "", code, count=1)
    app.write_text("namespace sol;\n%s\n" % code)
    tf.write_text('namespace sol;\ntest "zz compiles" { assert true }\n')
    rc, out = box(work, "blood", "check")
    if rc:
        return dict(res, diag=out[:1500])
    tf.write_text("namespace sol;\n%s\n" % t["tests"])
    rc, out = box(work, "blood", "test")
    m = re.search(r"executed=(\d+) passed=(\d+) failed=(\d+)", out)
    ok = int(m[2]) if m else 0
    return dict(res, compiled=True, n_pass=ok, passed=rc == 0 and ok == n, diag="" if rc == 0 else out[:1500])


JUDGE = {"clever": judge_clever, "clever-note": judge_clever, "blood": judge_blood}


def gen(lang, repair=False):
    """With repair: one more call for each task that failed, showing the previous answer and the compiler's output."""
    d = OUT / (lang + "-repair" if repair else lang)
    failed = {r["name"]: r for r in json.loads((OUT / (lang + ".json")).read_text()) if not r["passed"]} if repair else {}
    d.mkdir(parents=True, exist_ok=True)
    empty = WORK / "empty"
    empty.mkdir(parents=True, exist_ok=True)
    for t in tasks():
        f = d / (t["name"] + ".md")
        if f.exists() or (repair and t["name"] not in failed):
            continue
        ask = prompt(lang, t)
        if repair:
            ask += ("\n\nYour previous answer:\n```\n%s\n```\nIt failed with:\n%s\n\nReply with the corrected complete module "
                    "in one fenced block." % (extract((OUT / lang / f.name).read_text()), failed[t["name"]]["diag"]))
        p = subprocess.run(["claude", "-p", "--model", MODEL, "--effort", EFFORT, "--system-prompt", SYSTEM, "--tools", "",
                            "--safe-mode", "--no-session-persistence", "--output-format", "json"],
                           input=ask, capture_output=True, text=True, timeout=600, cwd=empty)
        try:
            j = json.loads(p.stdout)
        except ValueError:
            sys.exit("stop: %s %s" % (p.returncode, (p.stdout + p.stderr)[-600:]))
        if j.get("is_error"):
            sys.exit("stop: %s" % str(j)[:600])
        f.write_text(j["result"])
        print(t["name"], j.get("duration_ms"), flush=True)
        time.sleep(1.5)


def judge(lang, repair=False):
    res = []
    for t in tasks():
        f = OUT / lang / (t["name"] + ".md")
        fixed = OUT / (lang + "-repair") / f.name
        if repair and fixed.exists():
            f = fixed
        if not f.exists():
            continue
        work = WORK / lang / t["name"]
        work.mkdir(parents=True, exist_ok=True)
        r = dict(name=t["name"], **JUDGE[lang](t, extract(f.read_text()), work))
        res.append(r)
        print(t["name"], r["compiled"], r["n_pass"], "/", r["n_cases"], flush=True)
    if repair:
        lang += "-repair"
    (OUT / (lang + ".json")).write_text(json.dumps(res, indent=1) + "\n")
    print("%s: %d tasks, %d compiled, %d passed all cases" % (lang, len(res), sum(r["compiled"] for r in res), sum(r["passed"] for r in res)))


def selftest():
    t = tasks()[0]  # top_k_with_ties
    good = """partial fun top_k_with_ties(values: &Buf<I64>, k: U64): Buf<I64> {
  var rest = Buf<I64>()
  for (i in 0u64 until values.len) { rest.push(values[i]) }
  var out = Buf<I64>()
  while (out.len < rest.len) {
    var best = out.len
    for (i in out.len until rest.len) { if (rest[i] > rest[best]) { best = i } }
    val a = rest[best]
    val b = rest[out.len]
    rest[out.len] = a
    rest[best] = b
    if (out.len >= k && (k == 0u64 || a != out[k - 1u64])) { return out }
    out.push(a)
  }
  out
}
"""
    work = WORK / "selftest"
    work.mkdir(parents=True, exist_ok=True)
    print(judge_clever(t, good, work))
    print(judge_clever(t, good.replace("rest[i] > rest[best]", "rest[i] < rest[best]"), work))
    for t in tasks():
        print(t["name"], "|", clever_signature(t))


if __name__ == "__main__":
    {"gen": gen, "judge": judge, "selftest": lambda: selftest()}[sys.argv[1]](*sys.argv[2:])
