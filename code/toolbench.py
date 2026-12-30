#!/usr/bin/env python3
"""Tool bench: can a model build a whole working command line tool in Blood, on the first try and within a few more?
Same contracts and cases as the DeepSeek trial of 2026-12-23 (droprec: Python 5 of 5, Blood 2 of 5). The loop differs: that
trial let an agent use a shell for 30 turns; here the model answers with the whole file and is told what the compiler or the
visible cases said, plus the compiler's own signatures for the std names in the errors, which an agent with a shell could
look up. So compare models inside this loop, not against the old numbers.
usage: toolbench.py HOSTED_MODEL [--tools droprec,..|dev|final] [--n 3] [--turns 10] [--effort none|low|..] [--lang blood|python] [--no-guide] [--final-ok]
       toolbench.py ref        run every tool's Python reference on its own cases
Writes data/eval/tools-MODEL-LANG[-noguide][-EFFORT].jsonl; attempts already there are skipped."""
import argparse, concurrent.futures as cf, json, pathlib, re, shutil, subprocess, sys, tempfile, threading, time
from common import CALLS, DATA, HERE, compiler, rows
from judge import BLOOD, HOME, MEMORY, clip, extract, strip_tests

TOOLS = HERE / "tools"
# dev: looked at while improving. final: scored once per release candidate, never used to choose anything.
SPLIT = json.loads((TOOLS / "split.json").read_text()) if (TOOLS / "split.json").exists() else {"dev": ["droprec"], "final": []}


def boxed(d, argv, timeout):
    """No network, home hidden except the read-only compiler; only the work folder can be written."""
    cmd = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp", "--tmpfs", str(HOME),
           "--ro-bind", str(BLOOD.parent.parent), str(BLOOD.parent.parent), "--bind", str(d), str(d),
           "--unshare-all", "--die-with-parent", "--new-session", "--clearenv", "--setenv", "HOME", str(d),
           "--setenv", "PATH", "/usr/bin:/bin", "--setenv", "LANG", "C.UTF-8", "--setenv", "HARNESS_LOG", "",
           "--setenv", "BLOOD_CACHE_DIR", "/tmp/blood-cache",  # 0.0.24 refuses a cache inside the project, and HOME is the project
           "--chdir", str(d), "prlimit", f"--as={MEMORY}", "--core=0", *argv]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=timeout)
        return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        return 124, f"timeout after {timeout} s"


def lookup(d, diag):
    """The compiler's signatures for the std names in a build error, and the std types those signatures use."""
    p = d / "look"
    (p / "src").mkdir(parents=True, exist_ok=True)
    (p / "package.blood").write_text('Package {\n    name: "look"\n    entry: "look.main"\n    src: "src"\n}\n')
    (p / "src" / "look.blood").write_text("namespace look;\nfn main() {\n}\n")
    said, names, i = [], list(dict.fromkeys(re.findall(r"\bstd(?:\.\w+)+", diag)))[:8], 0
    while i < len(names) and i < 14:
        rc, out = boxed(p, [str(BLOOD), "show", names[i]], 30)
        if rc:  # no such name: list its module instead
            rc, out = boxed(p, [str(BLOOD), "map", "--sig", "--limit", "15", names[i].rpartition(".")[0] + ".*"], 30)
            out = f"{names[i]} does not exist. Its module has:\n{out}" if not rc else ""
        else:
            sig = boxed(p, [str(BLOOD), "show", "--sig", names[i]], 30)[1].strip()
            if " struct " not in out and " enum " not in out:
                out = sig
            names += [n for n in re.findall(r"\bstd(?:\.\w+)+", sig) if n not in names]
        if out.strip():
            said.append(out.strip()[:1500])
        i += 1
    shutil.rmtree(p)
    return "\n\nFrom the standard library:\n" + "\n".join(said)[:5000] if said else ""


def check(d, tool, code, lang, cases):
    """(built, passed, total, what to tell the model)."""
    total = len(json.loads((TOOLS / tool / f"{cases}.json").read_text()))
    if not code.strip():
        return False, 0, total, "no code in the answer"
    if lang == "python":
        (d / f"{tool}.py").write_text(code)
        cmd = ["/usr/bin/python3", str(d / f"{tool}.py")]
    else:
        (d / "src").mkdir(exist_ok=True)
        (d / "package.blood").write_text(f'Package {{\n    name: "{tool}"\n    entry: "{tool}.main"\n    src: "src"\n}}\n')
        body = re.sub(r"(?m)^\s*namespace\s+[\w.]+\s*;?\s*$", "", strip_tests(code), count=1)
        (d / "src" / f"{tool}.blood").write_text(f"namespace {tool};\n{body}\n")
        (d / tool).unlink(missing_ok=True)
        rc, out = boxed(d, [str(BLOOD), "build", "-o", tool], 120)
        if rc or not (d / tool).exists():
            return False, 0, total, "blood build failed:\n" + clip(out, 4000) + (lookup(d, clip(out, 4000)) if cases == "visible" else "")
        cmd = [str(d / tool)]
    shutil.copy(TOOLS / "harness.py", d / "harness.py")
    shutil.copy(TOOLS / tool / f"{cases}.json", d / "cases.json")
    _, out = boxed(d, ["/usr/bin/python3", "-I", str(d / "harness.py"), str(d / "cases.json"), *cmd], 600)
    (d / "cases.json").unlink()
    m = re.findall(r"^passed (\d+)/(\d+)$", out, re.M)
    return True, int(m[-1][0]) if m else 0, total, "It builds. The visible cases say:\n" + clip(out, 4000)


def first(tool, lang, guide):
    t = TOOLS / tool
    cases = "\n".join(json.dumps(c, ensure_ascii=False) for c in json.loads((t / "visible.json").read_text()))
    how = (f"Write the tool in Python 3, standard library only, as the single file {tool}.py." if lang == "python" else
           f"Write the tool in Blood (compiler 0.0.22) as the single file src/{tool}.blood in namespace {tool}, with a main function; "
           "package.blood is already there and names it as the entry. No packages beyond the standard library.")
    return ((f"Guide to Blood:\n<guide>\n{(DATA / 'GUIDE.md').read_text()}\n</guide>\n\n" if guide else "")
            + f"<contract>\n{(t / 'CONTRACT.md').read_text()}\n</contract>\n\n<harness.py>\n{(TOOLS / 'harness.py').read_text()}\n</harness.py>\n\n"
            + f"<visible_cases>\n{cases}\n</visible_cases>\n\n{how}\nHidden cases check the rest of the contract. "
            + f"Reply with one fenced ```{lang} code block holding the whole file.")


STOP = threading.Event()  # set when the run is told to end, so attempts stop after the turn they are in


def attempt(chat, tool, lang, n, turns, guide, root):
    """chat(messages) -> (text, usage dict). The model sees the task, its last file and the last result, not older ones."""
    t0, ask, last, best, log, use = time.time(), first(tool, lang, guide), None, (-1, ""), [], {}
    with tempfile.TemporaryDirectory(dir=root) as td:
        d = pathlib.Path(td)
        for turn in range(1, turns + 1):
            if STOP.is_set():
                raise RuntimeError("stopped")
            msgs = [{"role": "user", "content": ask}]
            if last:
                msgs += [{"role": "assistant", "content": f"```{lang}\n{last[0].strip()}\n```"},
                         {"role": "user", "content": last[1] + f"\n\nReply with the whole corrected file in one ```{lang} code block."}]
            text, u = chat(msgs)
            for k in ("prompt_tokens", "completion_tokens", "cost"):
                use[k] = use.get(k, 0) + (u.get(k) or 0)
            code = extract(text)
            built, ok, total, say = check(d, tool, code, lang, "visible")
            log.append([built, ok, u.get("completion_tokens"), "" if ok == total else say[:3000]])
            print(tool, n, "turn", turn, "built" if built else "no build", ok, u.get("finish", ""), u.get("completion_tokens"), flush=True)
            score = ok + 1 if built else 0
            if score > best[0]:
                best = (score, code)
            if ok == total:
                break
            last = (code, say)
        built, ok, total, _ = check(d, tool, best[1], lang, "hidden")
    solved = bool(built and ok == total and log[-1][1] == len(json.loads((TOOLS / tool / "visible.json").read_text())))
    return {"tool": tool, "n": n, "lang": lang, "guide": guide, "solved": solved, "first_try": solved and len(log) == 1, "built": built, "hidden": [ok, total], "turns": len(log), "log": log, "usage": use, "s": round(time.time() - t0), "code": best[1]}


def bench(chat, out, tools, n, turns=10, lang="blood", guide=True, workers=CALLS, extra=None):
    """Runs every missing attempt, appends to out, returns {tool: [solved on try 1, solved, attempts]} plus "all"."""
    done = {(r["tool"], r["n"]) for r in rows(out)}
    todo = [(t, i) for i in range(1, n + 1) for t in tools if (t, i) not in done]
    with tempfile.TemporaryDirectory(dir=DATA, prefix="tmp_tools") as root, cf.ThreadPoolExecutor(workers) as ex, out.open("a") as f:
        try:
            for x in cf.as_completed([ex.submit(attempt, chat, t, lang, i, turns, guide, root) for t, i in todo]):
                r = x.result()
                f.write(json.dumps({**r, "blood": compiler(), **(extra or {})}, ensure_ascii=False) + "\n"), f.flush()
                print(r["tool"], r["n"], "solved" if r["solved"] else "failed", "hidden", r["hidden"], "turns", r["turns"], r["usage"], flush=True)
        except BaseException:
            STOP.set()
            ex.shutdown(wait=False, cancel_futures=True)
            raise
    res = {}
    for r in rows(out):
        if r["tool"] in tools and r["n"] <= n:  # a file from a longer run holds more attempts than this one asked for
            for k in (r["tool"], "all"):
                a, b, c = res.get(k, (0, 0, 0))
                res[k] = (a + r.get("first_try", False), b + r["solved"], c + 1)
    return res


def main():
    p = argparse.ArgumentParser()
    p.add_argument("model"), p.add_argument("--tools", default="dev"), p.add_argument("--n", type=int, default=3)
    p.add_argument("--turns", type=int, default=10), p.add_argument("--effort", default="none"), p.add_argument("--lang", choices=("blood", "python"), default="blood")
    p.add_argument("--no-guide", action="store_true"), p.add_argument("--final-ok", action="store_true")
    a = p.parse_args()
    if a.model == "ref":
        bad = 0
        for t in sorted(x.parent.name for x in TOOLS.glob("*/ref.py")):
            with tempfile.TemporaryDirectory(dir=DATA, prefix="tmp_tools") as td:
                got = [check(pathlib.Path(td), t, (TOOLS / t / "ref.py").read_text(), "python", c)[1:3] for c in ("visible", "hidden")]
            bad += any(x != y or y == 0 for x, y in got)
            print(t, "visible", got[0], "hidden", got[1])
        sys.exit(bool(bad))
    tools = SPLIT.get(a.tools) or a.tools.split(",")
    if set(tools) & set(SPLIT["final"]) and not a.final_ok:
        sys.exit("these are final tools: they are scored once per release candidate; add --final-ok if this is one")
    import api
    guide = a.lang == "blood" and not a.no_guide
    out = DATA / "eval" / f"tools-{a.model}-{a.lang}{'' if guide or a.lang == 'python' else '-noguide'}{'' if a.effort == 'none' else '-' + a.effort}.jsonl"
    print(bench(lambda m: api.chat(a.model, m, max_tokens=64000, temperature=0.7, effort=a.effort), out, tools, a.n, a.turns, a.lang, guide), api.spent)


if __name__ == "__main__":
    main()
