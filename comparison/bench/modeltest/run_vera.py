#!/usr/bin/env python3
"""The run.py writing test for Vera: same tasks, model, settings and result files.

  run_vera.py gen vera [repair]   hosted calls (run.gen)
  run_vera.py judge vera [repair] run every saved answer in scripts/box.sh (run.judge)
  run_vera.py selftest            driver check: correct, wrong, and a stub per task

Vera's integers are i64 and Nat stops at 2^63-1, so a case holding a larger u64 cannot be written in Vera:
it is left out and n_cases is lower for that task (the diag says how many).
"""
import re, sys

import run

GUIDE = run.REPO / "vendor" / "vera" / "SKILL.md"
I63 = 2 ** 63 - 1


def vera_type(t):
    if t.startswith("Vec<"):
        return "Array<%s>" % vera_type(t[4:-1])
    if t.startswith("Option<"):
        return "Option<%s>" % vera_type(t[7:-1])
    return {"str": "String", "i64": "Int", "u64": "Nat", "bool": "Bool"}[t]


def vera_signature(t):
    name, params, ret = run.signature(t)
    return "public fn %s(%s -> @%s)" % (name, ", ".join("@" + vera_type(ty) for _, ty in params), vera_type(ret))


def prompt(lang, t):
    assert lang == "vera"
    names = ", ".join(n for n, _ in run.signature(t)[1])
    head = "%s\n-- parameters in order: %s" % (vera_signature(t), names)
    task, n = re.subn(r"pub fn \w+\(.*\) -> [^\n]+", lambda _: head, t["prompt"])
    assert n == 1, t["name"]
    return ("Guide to Vera:\n<guide>\n%s\n</guide>\n\nWrite this in Vera (compiler 0.2.11).\nReply with "
            "one fenced ```vera code block holding the complete module: no tests, no main.\n\n%s" % (GUIDE.read_text(), task))


def string(s):
    esc = {"\\": "\\\\", '"': '\\"', "\n": "\\n", "\t": "\\t", "\r": "\\r", "\0": "\\0"}
    return '"%s"' % "".join(esc.get(c) or ("\\u{%X}" % ord(c) if ord(c) < 32 else c) for c in s)


def literal(v, ty):
    if ty.startswith("Vec<"):
        return "[%s]" % ", ".join(literal(x, ty[4:-1]) for x in v)
    if ty == "str":
        return string(v)
    if ty == "bool":
        return "true" if v else "false"
    return str(v)


def equal(path, want, ty):
    """A Bool expression: the value at path (a slot, then indexes) equals want."""
    if ty.startswith("Vec<"):
        parts = ["array_length(%s) == %d" % (path, len(want))]
        parts += [equal("%s[%d]" % (path, i), x, ty[4:-1]) for i, x in enumerate(want)]
        return " && ".join(parts)
    return "%s == %s" % (path, literal(want, ty))


def fits(v):
    if isinstance(v, list):
        return all(map(fits, v))
    return not isinstance(v, int) or -I63 - 1 <= v <= I63


def case(t, k, args, want):
    name, params, ret = run.signature(t)
    call = "%s(%s)" % (name, ", ".join(literal(v, ty) for v, (_, ty) in zip(args, params)))
    rt = vera_type(ret)
    body = "  let @%s = %s;\n" % (rt, call)
    if ret.startswith("Option<"):
        inner = ret[7:-1]
        it = vera_type(inner)
        if want is None:
            arms = "    None -> true,\n    Some(@%s) -> false" % it
        else:
            arms = "    None -> false,\n    Some(@%s) -> %s" % (it, equal("@%s.0" % it, want, inner))
        body += "  match @%s.0 {\n%s\n  }" % (rt, arms)
    else:
        body += "  " + equal("@%s.0" % rt, want, ret)
    return ("public fn ccCase%d(-> @Bool)\n  requires(true)\n  ensures(true)\n  effects(<Diverge, IO>)\n{\n%s\n}\n"
            % (k, body))


def judge_vera(t, code, work):
    want = run.expected(t, work)
    cases = [(k, a, w) for k, (a, w) in enumerate(zip(t["inputs"], want)) if fits(a) and fits(w)]
    n, left_out = len(cases), len(want) - len(cases)
    res = {"compiled": False, "passed": False, "n_pass": 0, "n_cases": n, "diag": ""}
    (work / "m.vera").write_text(code)
    rc, out = run.box(work, "vera", "check", "m.vera")
    if rc:
        return dict(res, diag=out[:1500])
    (work / "t.vera").write_text(code + "\n\n" + "\n".join(case(t, *c) for c in cases))
    rc, out = run.box(work, "vera", "check", "t.vera")
    if rc:
        return dict(res, diag="driver: " + out[:1500])
    ok, bad = 0, []
    for k, _, _ in cases:
        rc, out = run.box(work, "vera", "run", "t.vera", "--fn", "ccCase%d" % k)
        if rc == 0 and out.splitlines()[-1:] == ["1"]:
            ok += 1
        elif rc and re.search(r"\[E[69]\d\d\]", out):
            return dict(res, diag=out[:1500])  # does not compile
        else:
            bad.append("case %d: %s" % (k, "wrong result" if rc == 0 else out[:500]))
    note = " (%d cases above 2^63-1 left out)" % left_out if left_out else ""
    return dict(res, compiled=True, n_pass=ok, passed=ok == n, diag=("; ".join(bad)[:1500] + note).strip())


run.prompt = prompt
run.JUDGE["vera"] = judge_vera

GOOD = """private fn desc(@Int, @Int -> @Ordering)
  requires(true)
  ensures(true)
  effects(pure)
{
  compare(@Int.0, @Int.1)
}

public fn top_k_with_ties(@Array<Int>, @Nat -> @Array<Int>)
  requires(true)
  ensures(true)
  effects(pure)
{
  let @Array<Int> = array_sort_by(@Array<Int>.0, fn(@Int, @Int -> @Ordering) effects(pure) { desc(@Int.1, @Int.0) });
  if @Nat.0 == 0 then {
    []
  } else {
    if @Nat.0 >= array_length(@Array<Int>.0) then {
      @Array<Int>.0
    } else {
      let @Int = @Array<Int>.0[@Nat.0 - 1];
      array_filter(@Array<Int>.0, fn(@Int -> @Bool) effects(pure) { @Int.0 >= @Int.1 })
    }
  }
}
"""


def stub(t):
    ret = vera_type(run.signature(t)[2])
    body = {"Int": "0", "Nat": "0", "Bool": "false", "String": '""'}.get(ret, "None" if ret.startswith("Option") else "[]")
    return "%s\n  requires(true)\n  ensures(true)\n  effects(pure)\n{\n  %s\n}\n" % (vera_signature(t), body)


def selftest():
    t = run.tasks()[0]
    work = run.WORK / "selftest-vera"
    work.mkdir(parents=True, exist_ok=True)
    print("good", judge_vera(t, GOOD, work))
    print("wrong", judge_vera(t, GOOD.replace("compare(@Int.0, @Int.1)", "compare(@Int.1, @Int.0)"), work))
    for t in run.tasks():
        work = run.WORK / "stub-vera" / t["name"]
        work.mkdir(parents=True, exist_ok=True)
        r = judge_vera(t, stub(t), work)
        print(t["name"], "|", r["compiled"], r["n_pass"], "/", r["n_cases"], r["diag"][:600] if not r["compiled"] else "", flush=True)


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "selftest":
        selftest()
    else:
        {"gen": run.gen, "judge": run.judge}[cmd](args[0], *args[1:])
