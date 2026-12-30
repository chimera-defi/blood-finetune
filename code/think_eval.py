#!/usr/bin/env python3
"""The evaluation grid (FIRST_PASS.md C): one free session scores several checkpoints in several answer modes, with or
without the manual, on the public problems, the dev tools, Python, the held-out functions and the POOL and SAME-KIND
program tasks.
usage: think_eval.py NAME ARM.. [--no-manual] [--lcb 100] [--offset 0] [--python N] [--functions N] [--pool N]
                     [--same-kind N] [--holdout FILE] [--tool-n 3] [--no-tools] [--effort 0.2]
       ARM is LABEL:MODE[:STATE_PATH]; no STATE_PATH means untrained, and those arms must come first.
       MODE: direct (at once, 4000 reply tokens) | forced (thinking, 12000) | free (thinking optional, 12000).
       --effort is the thinking effort of the forced and free prompts (the hosted API's "low" is 0.2); direct prompts keep
       the renderer's 0.9. Every row and result.json say which.
       The manual is in the prompt unless --no-manual (Python never has it: it is about Blood).
       --offset skips public Blood problems only; Python is the first N of the same list, as the saved SFT scores are.
       N of functions, pool and same-kind: the first N of a fixed shuffle. SAME-KIND is --holdout, POOL the other program tasks.
       Functions and SAME-KIND ids in data/leak/drop.json are not scored (dropped SAME-KIND tasks stay out of POOL too).
Writes out/NAME/{KEY_SET.jsonl,result.json}, KEY = LABEL-MODE[-noguide] (Python: LABEL-MODE_python). A rerun keeps the
rows already there. Exit 75: the API answered 429 or 403, do not rerun."""
import argparse, concurrent.futures as cf, json, random, signal, sys, tempfile, types
from common import CALLS, DATA, HERE, ask, compiler, rows, tasks
from judge import Judge, extract
import sft

TOOL_TOKENS = 16000  # per reply
CAPS = {"direct": 4000, "forced": 12000, "free": 12000}  # per reply, the other sets


def summary(out, key, base, cap):
    """Solved and reply tokens per solved item, failed tries included."""
    res = {}
    for name, file in (("lcb", f"{key}_lcb"), ("python", f"{base}_python"), ("functions", f"{key}_functions"),
                       ("pool", f"{key}_pool"), ("same_kind", f"{key}_same_kind")):
        got = rows(out / f"{file}.jsonl")
        if got:
            ok, used = sum(r["passed"] for r in got), sum(r["out_tokens"] for r in got)
            res[name] = {"solved": ok, "n": len(got), "thought": sum(bool(r.get("thought")) for r in got),
                         "capped": sum(r["out_tokens"] >= cap for r in got), "tokens_per_solved": round(used / ok) if ok else None}
    tools = rows(out / f"{key}_tools.jsonl")
    if tools:
        ok, used = sum(r["solved"] for r in tools), sum(r["usage"].get("completion_tokens", 0) for r in tools)
        res["tools"] = {"solved": ok, "n": len(tools), "first_try": sum(r["first_try"] for r in tools), "tokens_per_solved": round(used / ok) if ok else None}
    return res


def first(items, n, drop=frozenset()):
    """The first n of a fixed shuffle (the order sft.py scores the functions in); ids in drop (the leak check) are skipped."""
    items = list(items)
    random.Random(1).shuffle(items)
    return [x for x in items if x["id"] not in drop][:n]


def score_rows(chat, path, items, grade, effort):
    """One try per (id, prompt, extra); grade(code, extra) gives the row's verdict. Rows already in path are kept."""
    done = {r["id"] for r in rows(path)}

    def one(item):
        ident, prompt, extra = item
        try:
            text, _, used, thought = chat([{"role": "user", "content": prompt}])
        except Exception as e:  # as in sft.score_lcb: a refused request is a miss, anything else stops the run
            if getattr(getattr(e, "response", None), "status_code", 0) != 400:
                raise
            print("refused", ident, str(e)[:200], flush=True)
            text, used, thought = "", 0, False
        code = extract(text)
        return {"id": ident, **grade(code, extra), "code": code, "out_tokens": used, "thought": thought, "effort": effort}

    with cf.ThreadPoolExecutor(CALLS) as ex, path.open("a") as f:
        try:
            for x in cf.as_completed([ex.submit(one, i) for i in items if i[0] not in done]):
                f.write(json.dumps({**x.result(), "blood": compiler()}, ensure_ascii=False) + "\n")
                f.flush()
        except BaseException:
            ex.shutdown(wait=False, cancel_futures=True)
            raise
    res = rows(path)
    print(path.stem, "passed/compiled/n", [sum(r["passed"] for r in res), sum(r["compiled"] for r in res), len(res)], flush=True)


class Limited:
    """A sampler that lets no further request out once one got 429 or 403 (hit, shared by all of them)."""

    def __init__(self, inner, status, hit):
        self.inner, self.status, self.hit = inner, status, hit

    def _call(self, f):
        if self.hit:
            raise RuntimeError(f"stopped after HTTP {self.hit[0]}")
        try:
            return f()
        except Exception as e:
            if self.status(e):
                self.hit.append(self.status(e))
            raise

    def sample(self, **kw):
        future = self._call(lambda: self.inner.sample(**kw))
        return types.SimpleNamespace(result=lambda: self._call(future.result))


def parse_args(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("name"), p.add_argument("arms", nargs="+")
    p.add_argument("--no-manual", action="store_true")
    p.add_argument("--lcb", type=int, default=100), p.add_argument("--tool-n", type=int, default=3)
    p.add_argument("--no-tools", action="store_true")
    p.add_argument("--offset", type=int, default=0)  # public problems to skip: 100 is where FINAL starts
    for name in ("--python", "--functions", "--pool", "--same-kind"):
        p.add_argument(name, type=int, default=0)
    p.add_argument("--holdout", default=str(DATA / "holdout.txt"))
    p.add_argument("--effort", type=float, default=0.2)
    a = p.parse_args(argv)
    a.arms = [(x.split(":", 2) + [None])[:3] for x in a.arms]
    assert all(m in CAPS for _, m, _ in a.arms), "mode"
    labels = [f"{label}-{mode}" for label, mode, _ in a.arms]
    if len(set(labels)) < len(labels):
        p.error("two arms have the same LABEL-MODE; their rows would mix")
    assert not any(s is None and any(e[2] for e in a.arms[:i]) for i, (_, _, s) in enumerate(a.arms)), "untrained arms first"
    return a


def main(argv=None):
    a = parse_args(argv)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # so the free slot is released
    from fw import DirectRenderer, Run
    import rl  # importing it also stops the SDK from retrying a 429
    import reward, toolbench
    sft.DirectRenderer = DirectRenderer
    guide = not a.no_manual
    out = HERE / "out" / a.name
    out.mkdir(parents=True, exist_ok=True)
    result = json.loads((out / "result.json").read_text()) if (out / "result.json").exists() else {}
    for label, mode, state in a.arms:  # before the session: rows we keep must be from this checkpoint and compiler
        base = f"{label}-{mode}"
        for k in (base, base + "-noguide"):
            old, eff = result.get(k), sft.effort_of(mode, a.effort)
            if old and (old["state"], old["blood"], old.get("effort", sft.EFFORT)) != (state, compiler(), eff):
                sys.exit(f"{out}: {k} holds state {old['state']} on Blood {old['blood']} at effort {old.get('effort', sft.EFFORT)}; "
                         "use another NAME or LABEL")
        old = result.get(base + ("" if guide else "-noguide"))
        if old and old.get("offset", 0) != a.offset:
            sys.exit(f"{out}: {base} was scored at --offset {old.get('offset', 0)}, not {a.offset}; use another NAME or LABEL")
    sets = {}  # set name -> (items, grade)
    drop = json.loads((DATA / "leak" / "drop.json").read_text())  # set name -> ids the leak check dropped
    if a.pool or a.same_kind:
        held, programs = set(rl.read_holdout(a.holdout)), sorted(rl.program_rows(guide), key=lambda r: r["id"])
        missing = held - {r["id"] for r in programs}
        if missing:
            sys.exit(f"--holdout {a.holdout}: not program tasks: {sorted(missing)[:10]}")
        for name, n, inside in (("pool", a.pool, False), ("same_kind", a.same_kind, True)):
            if n:
                mine = first([r for r in programs if (r["id"] in held) == inside], n, set(drop["same_kind"]))  # in POOL too, should a holdout file omit them
                sets[name] = [(r["id"], r["prompt"], r["cases"]) for r in mine]
    if a.functions:
        sets["functions"] = [(t["id"], ask(t, guide), t["tests"]) for t in first(tasks("test"), a.functions, set(drop["functions"]))]
    python = []
    if a.python:
        import lcb
        python = [(q["id"], lcb.prompt(q, "python"), q) for q in lcb.problems(a.python)]
    work = DATA / "tmp_rl"
    work.mkdir(parents=True, exist_ok=True)
    samplers, hit = {}, []
    try:
        with Run("inkling", 32) as run, tempfile.TemporaryDirectory(dir=work) as root:
            judge = Judge(root, 2) if a.functions else None

            def program(code, cases):
                r = reward.grade(cases, code, root)
                return {"passed": r["reward"] == 1, **r}

            for label, mode, state in a.arms:
                if state not in samplers:
                    if state:
                        run.client.load_state_with_optimizer(state).result()
                    samplers[state] = Limited(run.sampler(f"think-{label}")[1], rl.limit_status, hit)
                sampler, base, cap = samplers[state], f"{label}-{mode}", CAPS[mode]
                key = base + ("" if guide else "-noguide")
                effort = sft.effort_of(mode, a.effort)
                result[key] = {**result.get(key, {}), "state": state, "blood": compiler(), "effort": effort, "offset": a.offset}
                save = lambda: (out / "result.json").write_text(json.dumps(result, indent=1))
                save()
                if a.lcb:
                    sft.score_lcb(run, f"{key}_lcb", sampler, out, a.lcb, "blood", guide, mode, cap, a.offset, effort)
                chat = sft.asker(run, sampler, mode, cap, effort=effort)
                for name, items in sets.items():
                    score_rows(chat, out / f"{key}_{name}.jsonl", items, judge.judge if name == "functions" else program, effort)
                if python:
                    score_rows(chat, out / f"{base}_python.jsonl", python, lambda code, q: lcb.judge(code, q, "python"), effort)
                if not a.no_tools:
                    toolbench.bench(sft.tool_chat(run, sampler, mode, TOOL_TOKENS, effort), out / f"{key}_tools.jsonl",
                                    toolbench.SPLIT["dev"], a.tool_n, 10, guide=guide, extra={"effort": effort})
                result[key].update(summary(out, key, base, cap))
                save()
                print(key, result[key], flush=True)
    except BaseException as e:
        status = hit[0] if hit else rl.limit_status(e)
        if not status:
            raise
        print("STOP:", status, str(e)[:300], file=sys.stderr, flush=True)
        sys.exit(rl.STOP_EXIT)


if __name__ == "__main__":
    main()
