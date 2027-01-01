#!/usr/bin/env python3
"""LoRA SFT on the free tier, scored on the held-out tasks before and after, inside one session.
usage: sft.py glm|inkling RUN_NAME [--repo N] [--epochs E] [--lr X] [--rank R] [--batch B] [--n-eval N] [--init STATE] [--tasks N] [--skip-repo N] [--guide] [--lcb N] [--base both|direct|think|none] [--holdout FILE] [--think ROLLOUTS [--think-no-guide] [--replay]] [--dry]
--init continues from the "state" path in an earlier out/RUN/result.json, so rounds can be chained; that
checkpoint is scored first, as "start". --tasks keeps only the first N checked-task pairs.
Writes out/RUN_NAME/{config.json,metrics.jsonl,base_direct.jsonl,epochN.jsonl,base_think.jsonl,result.json}"""
import argparse, concurrent.futures as cf, hashlib, json, pathlib, random, re, signal, sys, tempfile, threading, time, types
from common import CALLS, DATA, HERE, ask, compiler, grams, rows, table, tasks
from judge import Judge, extract

REPO_ASK = "Write the body of this Blood function from the `{ns}` package. Reply with one fenced ```blood code block holding the complete function.\n\n```blood\n{head}\n```"
FIX_ASK = "{task}\n\nThis attempt fails:\n```blood\n{code}\n```\nThe compiler or tests said:\n{diag}\n\nReply with the whole corrected module."
PROGRAM_ASK = """<contract>
{contract}
</contract>

<visible_cases>
{cases}
</visible_cases>

Write the tool in Blood (compiler 0.0.22) as the single file src/{name}.blood in namespace {name}, with a main function; package.blood is already there and names it as the entry. {packages}
Hidden cases check the rest of the contract. Reply with one fenced ```blood code block holding the whole file."""
fence = lambda c: f"```blood\n{c.strip()}\n```"


def holdout_ids(path):
    """Task ids kept out of training: one per line, # starts a comment line."""
    with open(path) as f:
        return {l.strip() for l in f if l.strip() and not l.strip().startswith("#")}


def training_pairs(n_repo, n_tasks=None, skip_repo=0, guide=False, holdout=frozenset()):
    """(user, assistant, source). Test tasks are excluded by common.tasks('train')."""
    byid, out = {t["id"]: t for t in tasks("train") if t["id"] not in holdout}, []
    for t in byid.values():
        if t.get("solution"):
            out.append((ask(t, guide), fence(t["solution"]), "task"))
    for s in rows(DATA / "solved.jsonl"):
        t = byid.get(s["id"])
        if t and s["code"]:
            out.append((ask(t, guide), fence(s["code"]), "task"))
            if s["tries"]:
                bad = s["tries"][-1]
                out.append((FIX_ASK.format(task=ask(t, guide), **bad), fence(s["code"]), "fix"))
    out = out[:n_tasks]
    held = tasks("test")
    names, seen = {t["name"] for t in held}, set().union(*(grams(f'{t["prompt"]} {t.get("solution") or ""} {t["tests"]}') for t in held))
    for r in rows(DATA / "tmp" / "repo_pairs.jsonl")[skip_repo:skip_repo + n_repo]:
        g = grams(r["sig"] + r["body"])
        if len(g & seen) > 0.2 * max(1, len(g)) or r["sig"].split("fn ")[-1].split("(")[0].split("<")[0].split(".")[-1].strip() in names:
            continue  # a test task's name or text
        out.append((REPO_ASK.format(ns=r["ns"], head=r["doc"] + r["sig"]), fence(r["sig"] + "\n" + r["body"]), "repo"))
    return out + program_pairs(guide, holdout)


def program_tasks():
    """(file, task) for every program task that is unlike the benchmark tools and held-out sets, and not set aside."""
    files = sorted((DATA / "programs").glob("[0-9]*.jsonl"))
    if not files:
        return  # the public repo ships no program data, and no tool contracts to compare it with
    from toolbench import TOOLS
    tools = [p for p in TOOLS.iterdir() if (p / "CONTRACT.md").exists()]
    held = [t["prompt"] for t in tasks("test") + rows(DATA / "sealed.jsonl")]
    held += [t["prompt"] for f in sorted((DATA / "bench").glob("*.jsonl")) for t in rows(f)]
    held += [t["spec"] for f in sorted((DATA / "items").glob("sealed*.jsonl")) for t in rows(f)]
    names = {p.name for p in tools}
    seen = set().union(*(grams((p / "CONTRACT.md").read_text()) for p in tools), *(grams(x) for x in held))
    aside = {r["id"] for r in rows(HERE.parent / "toolchain" / "set_aside.jsonl") if r["suite"] == "programs"}  # does not build on the current Blood
    for f in files:
        for t in rows(f):
            g = grams(t["prompt"])
            if t["id"] not in aside and program_name(t) not in names and len(g & seen) <= 0.2 * max(1, len(g)):
                yield f, t


def program_name(t):
    return re.sub(r"\W", "_", t["id"].partition("-")[2])


def program_ask(t, guide=False):
    """The question for a program task, worded the way toolbench.py asks for a tool."""
    cases = "\n".join(json.dumps({k: v for k, v in c.items() if k != "visible"}, ensure_ascii=False) for c in t["cases"] if c["visible"])
    return ((f"Guide to Blood:\n<guide>\n{(DATA / 'GUIDE.md').read_text()}\n</guide>\n\n" if guide else "")
            + PROGRAM_ASK.format(name=program_name(t), contract=t["prompt"], cases=cases,
                packages=f"It declares these packages of Blood's own, so use them: {', '.join(t['deps'])}." if t.get("deps") else "No packages beyond the standard library."))


def program_pairs(guide=False, holdout=frozenset()):
    """The solved file from the task alone, and from the last failed try."""
    out, logs = [], {}
    for f, t in program_tasks():
        if t["id"] in holdout:
            continue
        tries = logs.setdefault(f, rows(f.parent / "tries" / f.name))
        mine = [r for r in tries if r["id"] == t["id"]]
        if not (mine and mine[-1]["solved"]):
            continue
        q, good = program_ask(t, guide), fence(mine[-1]["code"])
        out.append((q, good, "program"))
        for bad in [r for r in mine if not r["solved"] and r["code"].strip() != mine[-1]["code"].strip()][-1:]:
            if bad["built"] and "FAIL" not in bad["say"]:
                continue  # only hidden cases failed, so the message says nothing to act on
            out.append(([{"role": "user", "content": q}, {"role": "assistant", "content": fence(bad["code"])},
                         {"role": "user", "content": bad["say"] + "\n\nReply with the whole corrected file in one ```blood code block."}], good, "repair"))
    return out


def think_pairs(path, per_task=3, cap=None, guide=True, holdout=frozenset()):
    """(user, assistant content with its thinking, "think") from sample.py rows that passed every case: the shortest
    per program first. cap drops answers over that many reply tokens."""
    byid, kept, out, long = {t["id"]: t for _, t in program_tasks() if t["id"] not in holdout}, {}, [], set()
    for r in sorted(rows(path), key=lambda r: r["tokens"]):
        if r["reward"] != 1 or r["id"] not in byid:
            continue
        if cap and r["tokens"] > cap:
            long.add(r["id"])
            continue
        text = "".join(x["text"] for x in r["content"] if x["type"] == "text")
        mine = kept.setdefault(r["id"], set())
        if len(mine) < per_task and extract(text) not in mine:
            mine.add(extract(text))
            out.append((program_ask(byid[r["id"]], guide), r["content"], "think"))
    print("think examples", len(out), "programs", len(kept), "programs dropped by the cap", len(long - set(kept)), flush=True)
    return out


def replay_steps(path, cap=None, guide=True, holdout=frozenset()):
    """Every passing answer of the groups an RL run trained on, one list per RL step, in step order. path is the run's
    rollouts.jsonl; trained.jsonl beside it names the groups (rl.py): a group's samples are the last len(rewards)
    lines with its row."""
    path = pathlib.Path(path)
    byid, logged, steps = {t["id"]: t for _, t in program_tasks()}, {}, {}
    for r in rows(path):
        logged.setdefault(r["row"], []).append(r)
    groups = rows(path.parent / "trained.jsonl")
    if not groups:
        sys.exit(f"--replay: no trained groups in {path.parent / 'trained.jsonl'}")
    long = 0
    for g in groups:
        got = logged.get(g["row"], [])[-len(g["rewards"]):]
        if sorted(r["reward"] for r in got) != sorted(g["rewards"]):
            sys.exit(f"--replay: step {g['step']} row {g['row']}: {path.name} does not match trained.jsonl")
        mine = steps.setdefault(g["step"], [])
        for r in got:
            if r["reward"] != 1 or r["id"] in holdout:
                continue
            if cap and r["tokens"] > cap:
                long += 1
                continue
            mine.append((program_ask(byid[r["id"]], guide), r["content"], "think"))
    out = [steps[s] for s in sorted(steps) if steps[s]]
    print("replay: steps", len(steps), "with a passing answer", len(out), "answers", sum(map(len, out)),
          "over the cap", long, flush=True)
    return out


def resume_changed(last, count, batches_hash):
    """Why a resume from the saved state "last" would not continue the same run, else None. batches_hash is None
    outside --replay; a state saved before it was recorded has none to compare."""
    if count != last["examples"]:
        return f"the examples changed since step {last['step']}: {last['examples']} then, {count} now"
    if batches_hash and last.get("batches_hash", batches_hash) != batches_hash:
        return f"the replay batches changed since step {last['step']} (same counts, other content or order)"


def score(run, name, sampler, test, outdir, direct=True, guide=False):
    """direct: the answer starts at once, as in training. Otherwise the model may think first."""
    from fireworks.training import sdk
    from training.renderer import get_text_content
    rend = DirectRenderer(run.renderer, run.tokenizer) if direct else run.renderer
    params = sdk.SamplingParams(max_tokens=4000 if direct else 12000, temperature=0.0, stop=rend.get_stop_sequences())

    lock = threading.Lock()  # the tokenizer is not thread-safe

    def one(t, j):
        with lock:
            prompt = rend.build_generation_prompt([{"role": "user", "content": ask(t, guide)}])
        toks = list(sampler.sample(prompt=prompt, num_samples=1, sampling_params=params).result().sequences[0].tokens)
        with lock:
            msg, _ = rend.parse_response(toks)
        code = extract(msg["content"] if direct else get_text_content(msg))
        return {"id": t["id"], "kind": t["kind"], **j.judge(code, t["tests"]), "code": code, "out_tokens": len(toks)}

    with tempfile.TemporaryDirectory(dir=DATA, prefix="tmp") as td, cf.ThreadPoolExecutor(CALLS) as ex, (outdir / f"{name}.jsonl").open("w") as f:
        j, res = Judge(td, 2), []
        try:
            for x in cf.as_completed([ex.submit(one, t, j) for t in test]):
                res.append(x.result())
                f.write(json.dumps({**res[-1], "blood": compiler()}, ensure_ascii=False) + "\n")
                f.flush()
        except BaseException:  # stop now, not after the whole queue
            ex.shutdown(wait=False, cancel_futures=True)
            raise
    print(name, "passed/compiled/n", table(res), flush=True)
    return table(res)


EFFORT = 0.9  # Inkling's "Thinking effort level" line as the training renderer writes it when none is set


def effort_of(mode, effort=None):
    """The effort line a prompt of this mode carries: at once it is always the renderer's own."""
    return EFFORT if mode == "direct" or effort is None else effort


def asker(run, sampler, mode="direct", max_tokens=4000, temperature=0.0, effort=None):
    """messages -> (answer text, prompt tokens, reply tokens, whether it thought). mode "direct": the answer starts at
    once, as in SFT. "free": the model's turn is left open, so it may think. "forced": a thinking block is opened for it
    (SFT on bare answers teaches the model to skip thinking, so "free" alone may never think).
    effort: the thinking effort of "free" and "forced" prompts (Inkling only; the hosted API's "low" is 0.2)."""
    from fireworks.training import sdk
    rend = DirectRenderer(run.renderer, run.tokenizer) if mode == "direct" else run.renderer
    if mode != "direct" and effort is not None:
        rend = type(run.renderer)(run.tokenizer, run.renderer.image_processor, reasoning_effort=effort)
    params = sdk.SamplingParams(max_tokens=max_tokens, temperature=temperature, stop=rend.get_stop_sequences())
    head = run.tokenizer.encode("<|message_model|><|content_thinking|>", add_special_tokens=False) if mode == "forced" else []
    lock = threading.Lock()  # the tokenizer is not thread-safe

    def ask_(messages):
        with lock:
            prompt = rend.build_generation_prompt(messages)
        if head:
            prompt = sdk.ModelInput.from_ints([int(x) for x in prompt.to_ints()] + head)
        toks = list(sampler.sample(prompt=prompt, num_samples=1, sampling_params=params).result().sequences[0].tokens)
        with lock:
            msg, _ = rend.parse_response(head + toks)
        if mode == "direct":
            return msg["content"], len(prompt.to_ints()), len(toks), False
        from training.renderer import get_text_content
        thought = any(p["type"] == "thinking" for p in msg["content"]) or bool(head)
        return get_text_content(msg), len(prompt.to_ints()), len(toks), thought

    return ask_


def score_lcb(run, name, sampler, outdir, n, lang="blood", guide=False, mode="direct", max_tokens=4000, offset=0, effort=None):
    """n Ag-LiveCodeBench-X problems (seed 1) after the first offset, one try each. Rows already in the file are kept."""
    import lcb
    chat = asker(run, sampler, mode, max_tokens, effort=effort)

    def one(q):
        try:
            text, _, used, thought = chat([{"role": "user", "content": lcb.prompt(q, lang, guide)}])
        except Exception as e:  # one refused request is a miss, not the end of the run; anything else (429, 403) still stops it
            r = getattr(e, "response", None)
            if getattr(r, "status_code", 0) != 400:
                raise
            print("refused", q["id"], str(e)[:200], flush=True)
            text, used, thought = "", 0, False
        code = extract(text)
        return {"id": q["id"], **lcb.judge(code, q, lang), "code": code, "out_tokens": used, "thought": thought, "effort": effort_of(mode, effort)}

    res = rows(outdir / f"{name}.jsonl")
    done = {r["id"] for r in res}
    with cf.ThreadPoolExecutor(CALLS) as ex, (outdir / f"{name}.jsonl").open("a") as f:
        try:
            for x in cf.as_completed([ex.submit(one, q) for q in lcb.problems(offset + n)[offset:] if q["id"] not in done]):
                res.append(x.result())
                f.write(json.dumps({**res[-1], "blood": compiler()}, ensure_ascii=False) + "\n")
                f.flush()
        except BaseException:
            ex.shutdown(wait=False, cancel_futures=True)
            raise
    out = [sum(r["passed"] for r in res), sum(r["compiled"] for r in res), len(res)]
    print(name, "passed/compiled/n", out, flush=True)
    return out


def tool_chat(run, sampler, mode="direct", max_tokens=12000, effort=None):
    """toolbench chat function over a checkpoint of this session."""
    ask_ = asker(run, sampler, mode, max_tokens, temperature=0.7, effort=effort)

    def chat(messages):
        text, n_in, n_out, _ = ask_(messages)
        return text, {"prompt_tokens": n_in, "completion_tokens": n_out}
    return chat


def main():
    p = argparse.ArgumentParser()
    p.add_argument("model"), p.add_argument("name")
    p.add_argument("--repo", type=int, default=3000), p.add_argument("--epochs", type=int, default=2)
    p.add_argument("--lr", type=float, default=1e-4), p.add_argument("--rank", type=int, default=32)
    p.add_argument("--batch", type=int, default=16), p.add_argument("--n-eval", type=int)
    p.add_argument("--max-len", type=int, default=4096), p.add_argument("--dry", action="store_true")
    p.add_argument("--init"), p.add_argument("--tasks", type=int)
    p.add_argument("--guide", action="store_true")  # put the guide in task prompts, in training and scoring
    p.add_argument("--lcb", type=int, default=0)  # with --init: also score N Ag-LiveCodeBench-X problems, in Blood and Python
    p.add_argument("--tool-n", type=int, default=3), p.add_argument("--tool-turns", type=int, default=10)
    p.add_argument("--tools", default="")  # with --init: toolbench.py on these tools or split ("dev"), with and without the guide
    p.add_argument("--no-tasks", action="store_true")  # with --init: skip the held-out tasks
    p.add_argument("--skip-repo", type=int, default=0)
    p.add_argument("--base", choices=("both", "direct", "think", "none"), default="both")
    p.add_argument("--save-every", type=int, default=10)  # steps between saved states, 0 for epoch ends only
    p.add_argument("--fresh-opt", action="store_true")  # load --init weights without its optimizer state
    p.add_argument("--resume", action="store_true")  # go on from the last saved state in out/RUN/result.json, same other flags
    p.add_argument("--think")  # sample.py rows.jsonl: train programs with their thinking (needs --max-len about 24000)
    p.add_argument("--think-cap", type=int)  # leave out passing answers longer than this many reply tokens
    p.add_argument("--think-no-guide", action="store_true")  # --think prompts without the manual
    p.add_argument("--replay", action="store_true")  # --think is an RL run's rollouts.jsonl: its passing answers, one update per step
    p.add_argument("--holdout")  # file of task ids never trained on
    p.add_argument("--beta2", type=float, default=0.999)  # Adam beta2
    p.add_argument("--eps", type=float, default=1e-8)  # Adam eps
    a = p.parse_args()
    if a.replay and not a.think:
        p.error("--replay needs --think")
    held_ids = holdout_ids(a.holdout) if a.holdout else set()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # so the free slot is released
    from fireworks.training import sdk
    from training.renderer import TrainOnWhat
    global DirectRenderer
    from fw import MODELS, DirectRenderer, Run
    if a.dry:  # no Run: building its service client already calls the API and creates a session there
        from training.renderer import get_renderer
        from training.renderer.tokenizer import get_tokenizer
        tok = get_tokenizer(MODELS[a.model][1])
        run = types.SimpleNamespace(tokenizer=tok, renderer=get_renderer(MODELS[a.model][2], tok))
    else:
        run = Run(a.model, a.rank)
    datums, count, trained, batches = [], {}, 0, []
    digest = hashlib.sha256()
    if a.replay:
        groups = replay_steps(a.think, a.think_cap, not a.think_no_guide, held_ids)
    else:
        pairs = training_pairs(a.repo, a.tasks, a.skip_repo, a.guide, held_ids)
        if a.think:  # answer-at-once program examples would teach the model to skip thinking again; single functions stay short
            pairs = [p for p in pairs if p[2] not in ("program", "repair")] + think_pairs(
                a.think, cap=a.think_cap, guide=not a.think_no_guide, holdout=held_ids)
        groups = [pairs]
    for group in groups:
        start = len(datums)
        for u, s, src in group:
            mi, w = run.renderer.build_supervised_example([*(u if isinstance(u, list) else [{"role": "user", "content": u}]), {"role": "assistant", "content": s}], train_on_what=TrainOnWhat.LAST_ASSISTANT_TURN)
            toks, w = [int(x) for x in mi.to_ints()], [float(x) for x in w.tolist()]
            if len(toks) > a.max_len or not any(w[1:]):
                continue
            if not datums:
                print(run.tokenizer.decode(toks)[-900:], flush=True)
            datums.append(sdk.Datum(model_input=sdk.ModelInput.from_ints(toks[:-1]), loss_fn_inputs={"target_tokens": toks[1:], "weights": w[1:]}))
            count[src] = count.get(src, 0) + 1
            digest.update(json.dumps([len(batches), toks, w]).encode())  # len(batches): the step this example is in
            trained += len(toks)
        if datums[start:]:
            batches.append(datums[start:])
    test = tasks("test")
    random.Random(1).shuffle(test)
    test = test[:a.n_eval]
    out = HERE / "out" / a.name
    out.mkdir(parents=True, exist_ok=True)
    batches_hash = digest.hexdigest() if a.replay else None
    cfg = {**vars(a), "batches_hash": batches_hash, "updates_per_epoch": len(batches) if a.replay else -(-len(datums) // a.batch), "examples": count, "tokens_per_epoch": trained, "test_tasks": len(test), "blood": compiler()}
    (out / "config.json").write_text(json.dumps(cfg, indent=1))
    print(cfg, flush=True)
    if a.dry:
        return
    result = json.loads((out / "result.json").read_text()) if a.resume and (out / "result.json").exists() else {}
    if a.resume and "last" not in result:
        sys.exit("nothing saved to resume from: run without --resume")
    done = result["last"]["step"] if a.resume else 0
    result["blood"] = compiler()
    why = done and resume_changed(result["last"], count, batches_hash)
    if why:
        sys.exit(why)
    with run, (out / "metrics.jsonl").open("a" if a.resume else "w", buffering=1) as log:
        save = lambda: (out / "result.json").write_text(json.dumps(result, indent=1))
        if a.base != "none":
            _, base = run.sampler("step0")
        if a.base in ("both", "direct"):
            result["base_direct"] = score(run, "base_direct", base, test, out, guide=a.guide)
        if a.resume:  # only now, so the untrained samplers above are untrained
            run.client.load_state_with_optimizer(result["last"]["state"]).result()
            a.init = None
        if a.init:
            (run.client.load_state if a.fresh_opt else run.client.load_state_with_optimizer)(a.init).result()
            if a.epochs:  # a second copy of the loaded state under this run (owner 12-27: it is also the launch model)
                result["init_copy"] = run.client.save_state("init-copy").result().path
                print("init copy", result["init_copy"], "of", a.init, flush=True)
                save()
            start = run.sampler("start")[1]
            result["start"] = {"state": a.init, "score": None if a.no_tasks else score(run, "start", start, test, out, guide=a.guide)}
            save()
            if a.tools:
                import toolbench
                names = toolbench.SPLIT.get(a.tools) or a.tools.split(",")
                for g in (True, False):
                    key = f"start_tools_{'guide' if g else 'noguide'}"
                    result[key] = toolbench.bench(tool_chat(run, start), out / f"{key}.jsonl", names, a.tool_n, a.tool_turns, guide=g)
                    print(key, result[key], flush=True)
                    save()
            for who, model in (("base", base if a.base != "none" else None), ("start", run.sampler("start-lcb")[1])) if a.lcb else ():
                for lang, guide in (("blood", False), ("blood", True), ("python", False)) if model else ():
                    if guide and not a.guide:
                        continue
                    key = f"{who}_lcb_{lang}{'_guide' if guide else ''}"
                    result[key] = score_lcb(run, key, model, out, a.lcb, lang, guide)
                    save()
        save()
        adam = sdk.AdamParams(learning_rate=a.lr, beta1=0.9, beta2=a.beta2, eps=a.eps, weight_decay=0.0, grad_clip_norm=1.0)
        step, rng = 0, random.Random(1)
        for ep in range(a.epochs):
            if not a.replay:  # replay keeps the RL steps: one update each, in order
                rng.shuffle(datums)
                batches = [datums[i:i + a.batch] for i in range(0, len(datums), a.batch)]
            for batch in batches:
                if step < done:
                    step += 1
                    continue
                t0 = time.time()
                fb = run.client.forward_backward(batch, "cross_entropy").result()
                run.client.optim_step(adam).result()
                step += 1
                m = dict(getattr(fb, "metrics", None) or {})
                n = m.get("response_tokens") or m.get("num_loss_tokens") or 1.0
                log.write(json.dumps({"step": step, "epoch": ep, "loss": m.get("loss:sum", 0) / max(float(n), 1), "s": round(time.time() - t0, 1)}) + "\n")
                if a.save_every and step % a.save_every == 0:
                    result["last"] = {"step": step, "examples": count, "batches_hash": batches_hash, "state": run.client.save_state(f"step{step}").result().path}
                    save()
            if f"epoch{ep + 1}" in result or step < done:
                continue
            result["state"] = run.client.save_state(f"ep{ep + 1}").result().path
            result["last"] = {"step": step, "examples": count, "batches_hash": batches_hash, "state": result["state"]}
            save()
            path, tuned = run.sampler(f"epoch{ep + 1}")
            result[f"epoch{ep + 1}"] = {"sampler": path, "score": None if a.replay and a.no_tasks else score(run, f"epoch{ep + 1}", tuned, test, out, guide=a.guide)}
            tuned.close()
            save()
        if a.base in ("both", "think"):  # slow, so last: the untrained model with its thinking on
            result["base_think"] = score(run, "base_think", base, test, out, direct=False, guide=a.guide)
            save()
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
