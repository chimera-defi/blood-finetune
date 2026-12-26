#!/usr/bin/env python3
"""The run.py writing test for AILANG: same tasks, cases, model and call settings.

  run_ailang.py gen [repair]     hosted calls (run.gen)
  run_ailang.py judge [repair]   compile and run saved answers (run.judge)
  run_ailang.py selftest         hand-written right and wrong answers, then a stub for every task
"""
import re, sys

import run


def ail_type(t):
    for head in ("Vec<", "Option<"):
        if t.startswith(head):
            inner = ail_type(t[len(head):-1])
            return "[%s]" % inner if head == "Vec<" else "Option[%s]" % inner
    return {"str": "string", "i64": "int", "u64": "int", "bool": "bool"}[t]


def ail_signature(t):
    name, params, ret = run.signature(t)
    return "export func %s(%s) -> %s" % (name, ", ".join("%s: %s" % (n, ail_type(ty)) for n, ty in params), ail_type(ret))


def guide():
    work = run.WORK / "ailang-guide"
    work.mkdir(parents=True, exist_ok=True)
    rc, out = run.box(work, "ailang", "prompt")
    assert rc == 0 and len(out) > 50000, out[:500]
    return out


def prompt(lang, t):
    task, n = re.subn(r"pub fn \w+\(.*\) -> [^\n]+", lambda _: ail_signature(t), t["prompt"])
    assert n == 1, t["name"]
    if "u64" in [ty for _, ty in run.signature(t)[1]]:
        task += ("\n\nAILANG's `int` is signed 64-bit: a u64 argument arrives as the same 64-bit pattern, so values of 2^63 "
                 "and above are negative numbers.")
    return ("Guide to AILANG:\n<guide>\n%s\n</guide>\n\nWrite this in AILANG (compiler 1.6.4).\nReply with one fenced "
            "```ailang code block holding the complete module: first line `module sol`, no tests, no main.\n\n%s"
            % (guide(), task))


def string(s):
    out = ""
    for c in s:
        if c in '\\"':
            out += "\\" + c
        elif c in "\n\t\r":
            out += {"\n": "\\n", "\t": "\\t", "\r": "\\r"}[c]
        elif ord(c) < 32:
            out += "\\x%02x" % ord(c)
        elif c == "$":
            out += "\\x24"  # a literal ${ would start interpolation
        else:
            out += c
    return '"%s"' % out


def literal(v, ty):
    if ty.startswith("Vec<"):
        return "[%s]" % ", ".join(literal(x, ty[4:-1]) for x in v)
    if ty.startswith("Option<"):
        return "None" if v is None else "Some(%s)" % literal(v, ty[7:-1])
    if ty == "str":
        return string(v)
    if ty == "bool":
        return "true" if v else "false"
    if v >= 2 ** 63:
        return "0x%016X" % v  # u64: int is signed 64-bit, so pass the same bit pattern
    if v == -2 ** 63:
        return "(-9223372036854775807 - 1)"
    return str(v)


def driver(t, want):
    name, params, ret = run.signature(t)
    funs, main = [], []
    for k, (args, exp) in enumerate(zip(t["inputs"], want)):
        call = "%s(%s)" % (name, ", ".join(literal(v, ty) for v, (_, ty) in zip(args, params)))
        funs.append("func ccCase%d() -> bool = %s == %s" % (k, call, literal(exp, ret)))
        main.append('  println(if ccCase%d() then "CC ok %d" else "CC no %d")' % (k, k, k))
    return "\n\n" + "\n\n".join(funs) + "\n\nexport func main() -> () ! {IO} {\n" + "\n".join(main) + "\n}\n"


def module(code, name):
    """The solution under the module name that matches its file."""
    line = "module %s" % name
    code, n = re.subn(r"(?m)^module[ \t]+\S+[ \t]*$", line, code, count=1)
    return code if n else line + "\n" + code


def judge_ailang(t, code, work):
    n = len(t["inputs"])
    want = run.expected(t, work)
    res = {"compiled": False, "passed": False, "n_pass": 0, "n_cases": n, "diag": ""}
    (work / "sol.ail").write_text(module(code, "sol"))
    rc, out = run.box(work, "ailang", "check", "sol.ail")
    if rc:
        return dict(res, diag=out[:1500])
    (work / "t.ail").write_text(module(code, "t").rstrip() + driver(t, want))
    rc, out = run.box(work, "ailang", "check", "t.ail")
    if rc:
        return dict(res, diag="driver: " + out[:1500])
    rc, out = run.box(work, "timeout", "120", "ailang", "run", "--caps", "IO", "t.ail")
    ok = len(re.findall(r"^CC ok", out, re.M))
    return dict(res, compiled=True, n_pass=ok, passed=ok == n and rc == 0, diag="" if ok == n else "rc=%d %s" % (rc, out[-800:]))


run.prompt = prompt
run.JUDGE["ailang"] = judge_ailang


def selftest():
    t = run.tasks()[0]  # top_k_with_ties
    good = """module sol
import std/list (sortBy, take, drop, filter, length, nth)

pure func desc(a: int, b: int) -> int = if a > b then -1 else if a < b then 1 else 0

export func top_k_with_ties(values: [int], k: int) -> [int] {
  let s = sortBy(desc, values)
  if k <= 0 then []
  else if k >= length(s) then s
  else match nth(s, k - 1) {
    Some(cut) => filter(\\x. x >= cut, s),
    None => s
  }
}
"""
    work = run.WORK / "selftest-ailang"
    work.mkdir(parents=True, exist_ok=True)
    print(judge_ailang(t, good, work))
    print(judge_ailang(t, good.replace("x >= cut", "x > cut"), work))
    zero = {"[": "[]", "Option": "None", "string": '""', "bool": "false", "int": "0"}
    for t in run.tasks():
        ret = ail_type(run.signature(t)[2])
        body = next(v for k, v in zero.items() if ret.startswith(k))
        imp = "import std/option (Option, Some, None)\n" if "Option[" in ail_signature(t) else ""
        r = judge_ailang(t, "module sol\n%s%s = %s\n" % (imp, ail_signature(t), body), work)
        print(t["name"], "|", ail_signature(t), "|", r["compiled"], r["n_pass"], "" if r["compiled"] else r["diag"])


if __name__ == "__main__":
    cmd, repair = sys.argv[1], sys.argv[2:] == ["repair"]
    {"gen": lambda: run.gen("ailang", repair), "judge": lambda: run.judge("ailang", repair), "selftest": selftest}[cmd]()
