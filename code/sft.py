#!/usr/bin/env python3
"""LoRA SFT on the free tier, scored on the held-out tasks before and after, inside one session.
usage: sft.py glm|inkling RUN_NAME [--repo N] [--epochs E] [--lr X] [--rank R] [--batch B] [--n-eval N] [--init STATE] [--tasks N] [--skip-repo N] [--base both|think|none] [--dry]
--init continues from the "state" path in an earlier out/RUN/result.json, so rounds can be chained; that
checkpoint is scored first, as "start". --tasks keeps only the first N checked-task pairs.
Writes out/RUN_NAME/{config.json,metrics.jsonl,base_direct.jsonl,epochN.jsonl,base_think.jsonl,result.json}"""
import argparse, concurrent.futures as cf, json, random, signal, sys, tempfile, threading, time
from common import DATA, HERE, ask, rows, table, tasks
from judge import Judge, extract

REPO_ASK = "Write the body of this Blood function from the `{ns}` package. Reply with one fenced ```blood code block holding the complete function.\n\n```blood\n{head}\n```"
FIX_ASK = "{task}\n\nThis attempt fails:\n```blood\n{code}\n```\nThe compiler or tests said:\n{diag}\n\nReply with the whole corrected module."
fence = lambda c: f"```blood\n{c.strip()}\n```"


def training_pairs(n_repo, n_tasks=None, skip_repo=0):
    """(user, assistant, source). Test tasks are excluded by common.tasks('train')."""
    byid, out = {t["id"]: t for t in tasks("train")}, []
    for t in byid.values():
        if t.get("solution"):
            out.append((ask(t), fence(t["solution"]), "task"))
    for s in rows(DATA / "solved.jsonl"):
        t = byid.get(s["id"])
        if t and s["code"]:
            out.append((ask(t), fence(s["code"]), "task"))
            if s["tries"]:
                bad = s["tries"][-1]
                out.append((FIX_ASK.format(task=ask(t), **bad), fence(s["code"]), "fix"))
    out = out[:n_tasks]
    for r in rows(DATA / "tmp" / "repo_pairs.jsonl")[skip_repo:skip_repo + n_repo]:
        out.append((REPO_ASK.format(ns=r["ns"], head=r["doc"] + r["sig"]), fence(r["sig"] + "\n" + r["body"]), "repo"))
    return out


def score(run, name, sampler, test, outdir, direct=True):
    """direct: the answer starts at once, as in training. Otherwise the model may think first."""
    from fireworks.training import sdk
    from training.renderer import get_text_content
    rend = DirectRenderer(run.renderer, run.tokenizer) if direct else run.renderer
    params = sdk.SamplingParams(max_tokens=4000 if direct else 12000, temperature=0.0, stop=rend.get_stop_sequences())

    lock = threading.Lock()  # the tokenizer is not thread-safe

    def one(t, j):
        with lock:
            prompt = rend.build_generation_prompt([{"role": "user", "content": ask(t)}])
        toks = list(sampler.sample(prompt=prompt, num_samples=1, sampling_params=params).result().sequences[0].tokens)
        with lock:
            msg, _ = rend.parse_response(toks)
        code = extract(msg["content"] if direct else get_text_content(msg))
        return {"id": t["id"], "kind": t["kind"], **j.judge(code, t["tests"]), "code": code, "out_tokens": len(toks)}

    with tempfile.TemporaryDirectory(dir=DATA, prefix="tmp") as td, cf.ThreadPoolExecutor(2) as ex, (outdir / f"{name}.jsonl").open("w") as f:
        j, res = Judge(td, 2), []
        try:
            for x in cf.as_completed([ex.submit(one, t, j) for t in test]):
                res.append(x.result())
                f.write(json.dumps(res[-1], ensure_ascii=False) + "\n")
                f.flush()
        except BaseException:  # stop now, not after the whole queue
            ex.shutdown(wait=False, cancel_futures=True)
            raise
    print(name, "passed/compiled/n", table(res), flush=True)
    return table(res)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("model"), p.add_argument("name")
    p.add_argument("--repo", type=int, default=3000), p.add_argument("--epochs", type=int, default=2)
    p.add_argument("--lr", type=float, default=1e-4), p.add_argument("--rank", type=int, default=32)
    p.add_argument("--batch", type=int, default=16), p.add_argument("--n-eval", type=int)
    p.add_argument("--max-len", type=int, default=4096), p.add_argument("--dry", action="store_true")
    p.add_argument("--init"), p.add_argument("--tasks", type=int)
    p.add_argument("--skip-repo", type=int, default=0)
    p.add_argument("--base", choices=("both", "think", "none"), default="both")
    a = p.parse_args()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # so the free slot is released
    from fireworks.training import sdk
    from training.renderer import TrainOnWhat
    global DirectRenderer
    from fw import DirectRenderer, Run
    run = Run(a.model, a.rank)
    pairs, datums, count, trained = training_pairs(a.repo, a.tasks, a.skip_repo), [], {}, 0
    for u, s, src in pairs:
        mi, w = run.renderer.build_supervised_example([{"role": "user", "content": u}, {"role": "assistant", "content": s}], train_on_what=TrainOnWhat.LAST_ASSISTANT_TURN)
        toks, w = [int(x) for x in mi.to_ints()], [float(x) for x in w.tolist()]
        if len(toks) > a.max_len or not any(w[1:]):
            continue
        if not datums:
            print(run.tokenizer.decode(toks)[-900:], flush=True)
        datums.append(sdk.Datum(model_input=sdk.ModelInput.from_ints(toks[:-1]), loss_fn_inputs={"target_tokens": toks[1:], "weights": w[1:]}))
        count[src] = count.get(src, 0) + 1
        trained += len(toks)
    test = tasks("test")
    random.Random(1).shuffle(test)
    test = test[:a.n_eval]
    out = HERE / "out" / a.name
    out.mkdir(parents=True, exist_ok=True)
    cfg = {**vars(a), "examples": count, "tokens_per_epoch": trained, "test_tasks": len(test)}
    (out / "config.json").write_text(json.dumps(cfg, indent=1))
    print(cfg, flush=True)
    if a.dry:
        run.service.close()
        return
    result = {}
    with run, (out / "metrics.jsonl").open("w", buffering=1) as log:
        save = lambda: (out / "result.json").write_text(json.dumps(result, indent=1))
        if a.base != "none":
            _, base = run.sampler("step0")
        if a.base == "both":
            result["base_direct"] = score(run, "base_direct", base, test, out)
        if a.init:
            run.client.load_state_with_optimizer(a.init).result()
            result["start"] = {"state": a.init, "score": score(run, "start", run.sampler("start")[1], test, out)}
        save()
        adam = sdk.AdamParams(learning_rate=a.lr, beta1=0.9, beta2=0.999, eps=1e-8, weight_decay=0.0, grad_clip_norm=1.0)
        step, rng = 0, random.Random(1)
        for ep in range(a.epochs):
            rng.shuffle(datums)
            for i in range(0, len(datums), a.batch):
                t0 = time.time()
                fb = run.client.forward_backward(datums[i:i + a.batch], "cross_entropy").result()
                run.client.optim_step(adam).result()
                step += 1
                m = dict(getattr(fb, "metrics", None) or {})
                n = m.get("response_tokens") or m.get("num_loss_tokens") or 1.0
                log.write(json.dumps({"step": step, "epoch": ep, "loss": m.get("loss:sum", 0) / max(float(n), 1), "s": round(time.time() - t0, 1)}) + "\n")
            result["state"] = run.client.save_state(f"ep{ep + 1}").result().path
            save()
            path, tuned = run.sampler(f"epoch{ep + 1}")
            result[f"epoch{ep + 1}"] = {"sampler": path, "score": score(run, f"epoch{ep + 1}", tuned, test, out)}
            tuned.close()
            save()
        if a.base != "none":  # slow, so last: the untrained model with its thinking on
            result["base_think"] = score(run, "base_think", base, test, out, direct=False)
            save()
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
