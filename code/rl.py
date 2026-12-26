#!/usr/bin/env python3
"""RL on the free tier from an SFT state, reward = every hidden test passes (--programs: see reward.py). The loop is the cookbook's
async serverless recipe, used by import; this file gives it prompts, the judge and the logs.
usage: rl.py glm|inkling NAME --init STATE_PATH (result.json "state") [--steps N --groups --samples --lr
       --max-tokens --concurrency --save-every --programs]
       --steps is per invocation; rerun the same command to resume from the last checkpoint
Writes out/NAME/{config.json,rows.jsonl,metrics.jsonl,rollouts.jsonl,recipe.jsonl,dataloader.json}"""
import argparse, asyncio, concurrent.futures as cf, json, logging, os, random, shutil, signal, sys
from common import DATA, HERE, ask, rows, tasks
from judge import Judge, extract, hack
from fw import MODELS, DirectRenderer  # reads the Platform key and pins FIREWORKS_TRAINING_TIER=free

ALPHA = 32  # fw.py passes none: SDK DEFAULT_LORA_ALPHA (fireworks/training/sdk/client.py:270); the SFT state needs it

class Log:
    def __init__(self, out, done):
        self.out, self.step, self.buf = out, done, []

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
             "mixed_share": 1 - len(skipped) / len(groups), "hacks": sum(bool(r["hack"]) for r in self.buf), "skipped": skipped}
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


def program_rows():
    from sft import program_ask, program_tasks
    # Tasks that need a package are left out: the sandbox has no package cache yet.
    return [{"id": t["id"], "prompt": program_ask(t), "cases": t["cases"]} for _, t in program_tasks() if not t.get("deps")]


def factory(a, log, judge, pool, setup):
    if a.programs:
        import reward
    from training.renderer import get_renderer
    from training.utils.rl.rollout import single_turn_renderer_rollout

    renderer = DirectRenderer(get_renderer(MODELS[a.model][2], setup.tokenizer), setup.tokenizer)
    gate = asyncio.Semaphore(a.concurrency)

    async def sample(*args, **kw):
        async with gate:
            try:
                return await setup.sampler.sample_with_prompt_tokens(*args, **kw)
            except Exception as e:
                if getattr(e, "status_code", None) in (403, 429):
                    print("STOP:", e.status_code, str(e)[:300], file=sys.stderr, flush=True)
                    os.kill(os.getpid(), signal.SIGTERM)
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
            log.add({"row": cursor_index, "id": row["id"], "reward": got, "compiled": r["compiled"],
                     "tokens": msg["n_tokens"], "hack": why, "diag": r["diag"], "code": code,
                     **({"visible": r["visible"], "hidden": r["hidden"]} if a.programs else {})})
            return got

        return await single_turn_renderer_rollout(
            row, renderer=renderer, sample_with_prompt_tokens=sample, reward_fn=grade,
            message_builder=lambda r: [{"role": "user", "content": r["prompt"] if a.programs else ask(r)}],
            sample_kwargs=setup.sample_kwargs, tokenizer=setup.tokenizer)

    return rollout_fn


def main():
    p = argparse.ArgumentParser()
    p.add_argument("model", choices=MODELS), p.add_argument("name"), p.add_argument("--init")
    p.add_argument("--steps", type=int, default=20), p.add_argument("--groups", type=int, default=8)
    p.add_argument("--samples", type=int, default=8), p.add_argument("--lr", type=float, default=3e-5)
    p.add_argument("--max-tokens", type=int, help="default 2000, with --programs 4000"), p.add_argument("--concurrency", type=int, default=2)
    p.add_argument("--save-every", type=int, default=2)
    p.add_argument("--programs", action="store_true", help="whole programs from data/programs instead of functions")
    a = p.parse_args()
    a.max_tokens = a.max_tokens or (4000 if a.programs else 2000)
    out = HERE / "out" / a.name
    out.mkdir(parents=True, exist_ok=True)
    cfg_file, manifest = out / "config.json", out / "dataloader.json"
    init = a.init
    if cfg_file.exists():
        old = json.loads(cfg_file.read_text())
        if (old["model"], old["init"], old.get("programs", False)) != (a.model, init, a.programs):
            sys.exit(f"{out} was started with model={old['model']} init={old['init']}; use another NAME")
    elif not init:
        sys.exit("--init is required for a new run")
    cfg_file.write_text(json.dumps({**vars(a), "init": init, "alpha": ALPHA, "rank": 32}, indent=1))
    # The task file grows while the pipeline runs; resume needs the same rows, so the first run keeps a copy.
    train_rows = rows(out / "rows.jsonl")
    if not train_rows:
        train_rows = program_rows() if a.programs else [{k: t[k] for k in ("id", "prompt", "tests")} for t in tasks("train")]
        random.Random(1).shuffle(train_rows)
        (out / "rows.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in train_rows))

    from training.recipes.experiment import async_rl_loop_serverless as loop
    from training.utils import WandBConfig
    from training.utils.rl.losses import has_reward_variance
    from training.utils.serverless import close_serverless_session

    where, step = {"init_from_checkpoint": init, "step_offset": 0, "resolved_rows_offset": 0}, 0
    if manifest.exists():  # our own checkpoint: the recipe takes step and row cursor from it
        ref, state = list(json.loads(manifest.read_text())["checkpoints"].items())[-1]
        where, step = {"init_from_checkpoint": ref}, state["step"]
    print("start from", where["init_from_checkpoint"], "at step", step, "rows", len(train_rows), flush=True)
    log, accepted, pulled, target = Log(out, step), [0], [0], a.steps * a.groups

    def mixed(group):  # train only on groups with both outcomes, and only as many as --steps needs
        keep = accepted[0] < target and has_reward_variance(group)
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
        return s

    loop.CursorDataLoader, loop._make_service = Loader, service
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # unwinds, so the free slot is released
    signal.signal(signal.SIGHUP, lambda *_: os.kill(os.getpid(), signal.SIGTERM))

    def progress(event, **kw):
        if event == "step_finished":
            log.flush()
        elif event in ("session_started", "checkpoint_saved"):
            print(event, kw, flush=True)

    config = loop.Config(
        base_model=MODELS[a.model][0], tokenizer_model=MODELS[a.model][1], learning_rate=a.lr, lora_rank=32,
        lora_alpha=ALPHA, completions_per_prompt=a.samples, prompt_groups_per_step=a.groups, min_group_size=2,
        max_completion_tokens=a.max_tokens, max_seq_len=16384, epochs=100, max_rows=len(train_rows),
        weight_decay=0.0, grad_clip_norm=1.0, max_concurrency_rollout_sample=a.samples, training_tier="free",
        snapshot_prefix=f"rl-{a.name}", log_path=str(out), metrics_file=str(out / "recipe.jsonl"),
        dcp_save_interval=a.save_every, wandb=WandBConfig(), **where)
    work = DATA / "tmp_rl" / f"{a.name}-judge"
    try:
        with cf.ThreadPoolExecutor(2) as pool:
            judge = Judge(work, 2)
            result = loop.main(
                config, rollout_fn_factory=lambda s: factory(a, log, judge, pool, s),
                dynamic_filter_fn=mixed, advantage_fn=advantages, rows=train_rows, progress_fn=progress)
        (out / "result.json").write_text(json.dumps(result, indent=1))
        print(json.dumps(result), flush=True)
    finally:
        log.flush(trained=False)  # samples of a step that never finished
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    main()
