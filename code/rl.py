#!/usr/bin/env python3
"""RL on the free tier from an SFT state, reward = every hidden test passes (--programs: see reward.py). The loop is the cookbook's
async serverless recipe, used by import; this file gives it prompts, the judge and the logs.
usage: rl.py glm|inkling NAME --init STATE_PATH (result.json "state") [--steps N --groups --samples --lr
       --max-tokens --concurrency --save-every --programs]
       --think --guide --max-seq-len --total --binary --fresh-opt --seed --holdout --advantage std|pass
       --steps is per invocation; rerun the same command to resume from the last checkpoint. --total N stops at step N
       counted over all invocations (rl_run.sh needs it). --think: a thinking block is opened for the model, only the text
       part is graded, the thinking tokens are trained too. --binary: train on 1 (all cases pass) or 0, the partial score is
       only logged as "score". --fresh-opt: the first start loads --init weights without its optimizer state (a resume
       always loads ours with it). --seed: row order. --holdout FILE: task ids (one per line, # comments) left out of rows.
       Exit 75: the API answered 429 or 403, do not rerun. Exit 2: refused arguments.
Writes out/NAME/{config.json,rows.jsonl,metrics.jsonl,rollouts.jsonl,trained.jsonl,recipe.jsonl,dataloader.json}
trained.jsonl: one line per group of each finished step, {step, row, id, rewards}. Its samples are the LAST len(rewards)
rollouts.jsonl lines with that "row" (earlier ones are from a retried group or a stopped step)."""
import argparse, asyncio, concurrent.futures as cf, json, logging, os, pathlib, random, re, shutil, signal, sys
from common import DATA, HERE, ask, compiler, rows, tasks
from judge import Judge, extract, hack
from fw import MODELS, DirectRenderer  # reads the Platform key and pins FIREWORKS_TRAINING_TIER=free
from fireworks.training.sdk import errors, sampling

ALPHA = 32  # fw.py passes none: SDK DEFAULT_LORA_ALPHA (fireworks/training/sdk/client.py:270); the SFT state needs it

STOP_EXIT, STOPPED = 75, []  # STOPPED: the 429/403 that ended this process

# The first 429 stops the run: the SDK must not retry it (sampler loop: sampling.py, REST calls: errors.py).
sampling.DeploymentSampler._RETRY_HTTP_TRANSIENT_CODES = tuple(
    c for c in sampling.DeploymentSampler._RETRY_HTTP_TRANSIENT_CODES if c != 429)
errors.RETRYABLE_STATUS_CODES = tuple(c for c in errors.RETRYABLE_STATUS_CODES if c != 429)


def limit_status(e):
    """429 or 403 if e or its cause is one, else None. Sampling ends in SamplingRequestError.final_status (retried
    statuses) or a raw httpx error with response.status_code (403)."""
    for _ in range(5):
        if e is None:
            return None
        for s in (getattr(e, "final_status", None), getattr(getattr(e, "response", None), "status_code", None),
                  getattr(e, "status_code", None)):
            if s in (403, 429):
                return s
        e = e.__cause__ or e.__context__


def stop_on_limit(e):
    """Signal once: the recipe's handler cancels and releases the session, a second signal would os._exit and hold it."""
    status = limit_status(e)
    if status and not STOPPED:
        STOPPED.append(status)  # before the signal: later samples must not reach the API
        print("STOP:", status, str(e)[:300], file=sys.stderr, flush=True)
        os.kill(os.getpid(), signal.SIGTERM)


def exit_code(e):
    """Exit code for what ended the training loop, None to let it raise. The recipe turns a signal into its own
    SystemExit (code 1), which rl_run.sh would take for a crash. "Run X is still active" (our slot, whatever its
    status) is not a stop: rl_run.sh releases the stale session and tries again."""
    if not STOPPED and type(e).__name__ == "FreeTierError" and "is still active" in str(e):
        return None
    if STOPPED or limit_status(e):
        return STOP_EXIT
    return {"SIGTERM": 143, "SIGINT": 130}.get(getattr(e, "signal_name", None))


class ThinkRenderer:
    """sft.asker mode "forced": the prompt ends inside an opened thinking block, so the head is prompt (loss mask 0) and
    every sampled token, thinking and answer, is completion (trained). Only the text part is handed to the grader."""

    def __init__(self, inner, tokenizer):
        self.inner = inner
        self.head = tokenizer.encode("<|message_model|><|content_thinking|>", add_special_tokens=False)

    def build_generation_prompt(self, messages, **_):
        from fireworks.training import sdk

        return sdk.ModelInput.from_ints([int(x) for x in self.inner.build_generation_prompt(messages).to_ints()] + self.head)

    def get_stop_sequences(self):
        return self.inner.get_stop_sequences()

    def parse_response(self, tokens):
        from training.renderer import get_text_content

        msg, end = self.inner.parse_response(self.head + list(tokens))
        return {"role": "assistant", "content": get_text_content(msg), "parts": msg["content"], "n_tokens": len(tokens)}, end


class Log:
    def __init__(self, out, done, cap=None):
        self.out, self.step, self.buf, self.cap = out, done, [], cap  # cap: --max-tokens

    def add(self, rec):
        rec = {"step": self.step + 1, **rec}
        self.buf.append(rec)
        with (self.out / "rollouts.jsonl").open("a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def flush(self, trained=True):
        if not self.buf:
            return
        groups = {}
        for r in self.buf:
            groups.setdefault((r["row"], r["id"]), []).append(r["reward"])
        skipped = [k[1] for k, v in groups.items() if len(set(v)) < 2]
        n = len(self.buf)
        m = {"step": self.step + 1, "trained": trained, "samples": n,
             "compile_rate": sum(r["compiled"] for r in self.buf) / n, "pass_rate": sum(r["reward"] == 1 for r in self.buf) / n,
             "mean_reward": sum(r["reward"] for r in self.buf) / n,
             "mean_tokens": sum(r["tokens"] for r in self.buf) / n, "groups": len(groups),
             "mixed_share": 1 - len(skipped) / len(groups), "hacks": sum(bool(r["hack"]) for r in self.buf), "skipped": skipped,
             "capped": sum(bool(self.cap) and r["tokens"] >= self.cap for r in self.buf)}
        with (self.out / "metrics.jsonl").open("a") as f:
            f.write(json.dumps(m) + "\n")
        print(json.dumps({k: v for k, v in m.items() if k != "skipped"} | {"skipped": len(skipped)}), flush=True)
        self.buf, self.step = [], self.step + trained


def advantages(rewards):
    """The recipe's (r - mean) / std, but std is at least 0.25: a group split only by a little partial credit must not
    push as hard as one split between passing and failing."""
    mean = sum(rewards) / len(rewards)
    std = (sum((r - mean) ** 2 for r in rewards) / max(1, len(rewards) - 1)) ** 0.5
    return [(r - mean) / max(std, 0.25) for r in rewards]


def pass_advantages(rewards):
    """--advantage pass: 1 for a passing sample, 0 for a failing one."""
    return [float(r == 1) for r in rewards]


class Trained:
    """Which groups each optimizer step was really trained on: a group is noted when the recipe puts it into a step's
    batch, and written only once that step is finished. A resume drops the lines of steps it will train again."""

    def __init__(self, out, done, effort=0.9):
        self.path, self.pending, self.effort = out / "trained.jsonl", {}, effort
        if self.path.exists():
            kept = [r for r in rows(self.path) if r["step"] <= done]
            self.path.write_text("".join(json.dumps(r) + "\n" for r in kept))

    def add(self, step, row, group):
        self.pending.setdefault(step, []).append(
            {"step": step, "row": row, "id": (group.row_meta or {}).get("row_id"), "rewards": list(group.rewards), "effort": self.effort})

    def finish(self, step):
        with self.path.open("a") as f:
            f.write("".join(json.dumps(r) + "\n" for r in self.pending.pop(step, [])))


def read_holdout(path):
    lines = (l.strip() for l in pathlib.Path(path).read_text().splitlines())
    return sorted({l for l in lines if l and not l.startswith("#")})


def program_rows(guide=False):
    from sft import program_ask, program_tasks
    # Tasks that need a package are left out: the sandbox has no package cache yet.
    # 18-merge-intervals shares name and idea with a held-out function, and held-out functions never go into training.
    return [{"id": t["id"], "prompt": program_ask(t, guide), "cases": t["cases"]} for _, t in program_tasks()
            if not t.get("deps") and t["id"] != "18-merge-intervals"]


def factory(a, log, judge, pool, setup):
    if a.programs:
        import reward
    from training.renderer import get_renderer
    from training.utils.rl.rollout import single_turn_renderer_rollout

    inner = get_renderer(MODELS[a.model][2], setup.tokenizer)
    if a.think:
        inner = type(inner)(setup.tokenizer, inner.image_processor, reasoning_effort=a.effort)
    renderer = (ThinkRenderer if a.think else DirectRenderer)(inner, setup.tokenizer)
    gate = asyncio.Semaphore(a.concurrency)

    async def sample(*args, **kw):
        async with gate:
            if STOPPED:
                raise RuntimeError(f"stopped after HTTP {STOPPED[0]}")
            try:
                return await setup.sampler.sample_with_prompt_tokens(*args, **kw)
            except Exception as e:
                stop_on_limit(e)
                raise

    async def rollout_fn(row, cursor_index=0):
        async def grade(row, msg, _ok):
            code = extract(msg["content"])
            run = asyncio.get_running_loop().run_in_executor
            if a.programs:
                r, why = await run(pool, reward.grade, row["cases"], code, judge.root), ""
                got = r["reward"]
            else:
                why = hack(code)
                r = await run(pool, judge.judge, code, row["tests"])
                got = float(r["passed"] and not why)
            score = got
            if msg["n_tokens"] >= a.max_tokens:  # a reply cut off at the cap is a failure; "score" keeps what it graded
                got = 0.0
            if a.binary:
                got = float(got == 1)
            log.add({"row": cursor_index, "id": row["id"], "reward": got, "score": score, "compiled": r["compiled"],
                     "tokens": msg["n_tokens"], "hack": why, "diag": r["diag"], "code": code, "effort": a.effort,
                     # the whole reply, thinking included, as sft.think_pairs reads it
                     "content": msg.get("parts") or [{"type": "text", "text": msg["content"]}],
                     **({"visible": r["visible"], "hidden": r["hidden"]} if a.programs else {})})
            return got

        return await single_turn_renderer_rollout(
            row, renderer=renderer, sample_with_prompt_tokens=sample, reward_fn=grade,
            message_builder=lambda r: [{"role": "user", "content": r["prompt"] if a.programs else ask(r, a.guide)}],
            sample_kwargs=setup.sample_kwargs, tokenizer=setup.tokenizer)

    return rollout_fn


def refuse(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


def parse_args(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("model", choices=MODELS), p.add_argument("name"), p.add_argument("--init")
    p.add_argument("--steps", type=int, default=20), p.add_argument("--groups", type=int, default=8)
    p.add_argument("--samples", type=int, default=8), p.add_argument("--lr", type=float, default=3e-5)
    p.add_argument("--max-tokens", type=int, help="default 2000, with --programs 4000, with --think 12000")
    p.add_argument("--max-seq-len", type=int, help="prompt plus reply, default 16384, with --guide 34000")
    p.add_argument("--concurrency", type=int, default=2), p.add_argument("--total", type=int, help="stop at this step")
    p.add_argument("--think", action="store_true", help="think first, grade only the text part (inkling)")
    p.add_argument("--effort", type=float, help="thinking effort of --think prompts, default 0.2; at once it stays 0.9")
    p.add_argument("--guide", action="store_true", help="put the Blood guide in every prompt")
    p.add_argument("--save-every", type=int, default=2)
    p.add_argument("--programs", action="store_true", help="whole programs from data/programs instead of functions")
    p.add_argument("--binary", action="store_true", help="train on 1 or 0; the partial score is only logged")
    p.add_argument("--fresh-opt", action="store_true", help="first start: load --init without its optimizer state")
    p.add_argument("--seed", type=int, default=1, help="row order")
    p.add_argument("--holdout", help="file of task ids left out of rows")
    p.add_argument("--advantage", choices=("std", "pass"), default="std", help="std: normalised reward; pass: 1 for a pass, 0 otherwise, and groups with a pass are kept")
    a = p.parse_args(argv)
    a.holdout_ids = []  # main() reads the file
    if a.effort is not None and not a.think:
        p.error("--effort goes with --think")
    from sft import EFFORT
    a.effort = EFFORT if not a.think else 0.2 if a.effort is None else a.effort
    a.max_tokens = a.max_tokens or (12000 if a.think else 4000 if a.programs else 2000)
    a.max_seq_len = a.max_seq_len or (34000 if a.guide else 16384)
    return a


def check_resume(old, a):
    """Refuse a resume that would change what the checkpoint was trained on."""
    if (old["model"], old["init"], old.get("programs", False)) != (a.model, a.init, a.programs):
        return f"was started with model={old['model']} init={old['init']} programs={old.get('programs', False)}; use another NAME"
    before = {"max_seq_len": 16384, "think": False, "guide": False, "binary": False, "fresh_opt": False, "seed": 1,
              "holdout_ids": [], "effort": 0.9, "advantage": "std"}  # configs written before these flags
    changed = [f"--{k.replace('_', '-')} was {old.get(k, before.get(k))}, is {getattr(a, k)}"
               for k in ("max_tokens", "max_seq_len", "samples", "groups", "lr", "think", "guide", "binary", "fresh_opt",
                         "seed", "holdout_ids", "effort", "advantage")
               if old.get(k, before.get(k)) != getattr(a, k)]
    if changed:
        return f"cannot resume with changed settings ({'; '.join(changed)}); use the same ones or another NAME"


def main():
    a = parse_args()
    if not re.fullmatch(r"\w[\w.-]*", a.name):
        refuse("NAME must be a plain name: letters, digits, _ . -")
    if a.think and a.model != "inkling":
        refuse("--think uses Inkling's thinking markers: inkling only")
    out = HERE / "out" / a.name
    out.mkdir(parents=True, exist_ok=True)
    cfg_file, manifest = out / "config.json", out / "dataloader.json"
    init = a.init
    if a.holdout:
        try:
            a.holdout_ids = read_holdout(a.holdout)
        except OSError as e:
            refuse(f"--holdout: {e}")
    if cfg_file.exists():
        old = json.loads(cfg_file.read_text())
        why = check_resume(old, a)
        if why:
            refuse(f"{out} {why}")
        if old.get("blood") != compiler():
            refuse(f"{out} was started on Blood {old.get('blood') or '(version unknown: saved config has no blood field)'}, this is {compiler()}: "
                     "finish it on its own version or use another NAME, change versions between runs")
    elif not init:
        refuse("--init is required for a new run")
    # The task file grows while the pipeline runs; resume needs the same rows, so the first run keeps a copy.
    train_rows, new_rows = rows(out / "rows.jsonl"), False
    if not train_rows:
        train_rows = program_rows(a.guide) if a.programs else [{k: t[k] for k in ("id", "prompt", "tests")} for t in tasks("train")]
        held, unknown = set(a.holdout_ids), set(a.holdout_ids) - {r["id"] for r in train_rows}
        if unknown:
            refuse(f"--holdout {a.holdout}: {len(unknown)} ids are not {'program' if a.programs else 'training'} tasks: {sorted(unknown)[:10]}")
        train_rows, new_rows = [r for r in train_rows if r["id"] not in held], True
        if held:
            print("holdout:", len(held), "tasks left out", flush=True)
        random.Random(a.seed).shuffle(train_rows)
    cfg_file.write_text(json.dumps({**vars(a), "init": init, "alpha": ALPHA, "rank": 32, "blood": compiler()}, indent=1))
    if new_rows:
        (out / "rows.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in train_rows))

    from training.recipes.experiment import async_rl_loop_serverless as loop
    from training.utils import WandBConfig
    from training.utils.rl.async_rl.batch import OptimizerBatch
    from training.utils.rl.losses import has_reward_variance
    from training.utils.serverless import close_serverless_session

    where, step = {"init_from_checkpoint": init, "step_offset": 0, "resolved_rows_offset": 0}, 0
    if manifest.exists():  # our own checkpoint: the recipe takes step and row cursor from it
        ref, state = list(json.loads(manifest.read_text())["checkpoints"].items())[-1]
        where, step = {"init_from_checkpoint": ref}, state["step"]
    if a.total is not None and step >= a.total:
        print("already at step", step, "of --total", a.total)
        return
    print("start from", where["init_from_checkpoint"], "at step", step, "rows", len(train_rows), flush=True)
    steps = a.steps if a.total is None else a.total - step
    log, accepted, pulled, target = Log(out, step, a.max_tokens), [0], [0], steps * a.groups
    trained = Trained(out, step, a.effort)
    first_start = not manifest.exists()
    append = OptimizerBatch._append_group

    def noted(batch, **kw):  # batch_id is the step counted over all invocations, source_token the row cursor
        append(batch, **kw)
        trained.add(batch.batch_id, kw["source_token"], kw["group"])

    def mixed(group):  # train only on groups with both outcomes (--advantage pass: at least one pass), and only as many as --steps needs
        keep = accepted[0] < target and (any(r == 1 for r in group.rewards) if a.advantage == "pass" else has_reward_variance(group))
        accepted[0] += keep
        return keep


    class Loader(loop.CursorDataLoader):  # the recipe has no step limit: end the row stream instead
        def __next__(self):
            if accepted[0] >= target or pulled[0] >= target * 8:  # 8x: give up if nearly all groups are uniform
                raise StopIteration
            pulled[0] += 1
            return super().__next__()

    make = loop._make_service

    def service(*args):  # the recipe only closes the service; also give the free slot back, on every exit
        s = make(*args)
        close = s.close

        def release():
            try:
                if getattr(s, "training_session_id", None):
                    close_serverless_session(s)
                    print("session released", flush=True)
            except Exception as e:
                print("SESSION NOT RELEASED:", type(e).__name__, str(e)[:300], file=sys.stderr, flush=True)
            finally:
                close()

        s.close = release
        if a.fresh_opt and first_start:  # the recipe only knows load_state_with_optimizer
            create = s.create_lora_training_client

            def weights_only(*args, **kw):
                client = create(*args, **kw)
                client.load_state_with_optimizer = client.load_state
                print("fresh optimizer: loading weights only", flush=True)
                return client

            s.create_lora_training_client = weights_only
        return s

    loop.CursorDataLoader, loop._make_service, OptimizerBatch._append_group = Loader, service, noted
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # outside loop.main, which installs its own handlers
    signal.signal(signal.SIGHUP, lambda *_: os.kill(os.getpid(), signal.SIGTERM))

    def progress(event, **kw):
        if event == "step_finished":
            trained.finish(kw["step"])  # first: the recipe swallows an error here and stops calling progress
            log.flush()
        elif event in ("session_started", "checkpoint_saved"):
            print(event, kw, flush=True)

    config = loop.Config(
        base_model=MODELS[a.model][0], tokenizer_model=MODELS[a.model][1], learning_rate=a.lr, lora_rank=32,
        lora_alpha=ALPHA, completions_per_prompt=a.samples, prompt_groups_per_step=a.groups, min_group_size=2,
        max_completion_tokens=a.max_tokens, max_seq_len=a.max_seq_len, epochs=100, max_rows=len(train_rows),
        weight_decay=0.0, grad_clip_norm=1.0, max_concurrency_rollout_sample=a.samples, training_tier="free",
        snapshot_prefix=f"rl-{a.name}", log_path=str(out), metrics_file=str(out / "recipe.jsonl"),
        dcp_save_interval=a.save_every, wandb=WandBConfig(), **where)
    work = DATA / "tmp_rl" / f"{a.name}-judge"
    try:
        with cf.ThreadPoolExecutor(2) as pool:
            judge = Judge(work, 2)
            result = loop.main(
                config, rollout_fn_factory=lambda s: factory(a, log, judge, pool, s),
                dynamic_filter_fn=mixed, advantage_fn=advantages if a.advantage == "std" else pass_advantages, rows=train_rows, progress_fn=progress)
        if STOPPED:  # the loop finished before the signal could cancel it
            sys.exit(STOP_EXIT)
        result = {**result, "blood": compiler(), "effort": a.effort}
        (out / "result.json").write_text(json.dumps(result, indent=1))
        print(json.dumps(result), flush=True)
    except BaseException as e:
        code = exit_code(e)
        if code is None:
            raise
        print(f"ended: {type(e).__name__}: {str(e)[:300]} -> exit {code}", file=sys.stderr, flush=True)
        sys.exit(code)
    finally:
        log.flush(trained=False)  # samples of a step that never finished
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    main()
