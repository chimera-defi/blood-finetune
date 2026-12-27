#!/usr/bin/env python3
"""Does thinking bring whole programs back? One free session scores several checkpoints in several answer modes, all
with the guide, on the dev tools and the public problems.
usage: think_eval.py NAME ARM.. [--lcb 100] [--tool-n 3] [--no-tools]
       ARM is LABEL:MODE[:STATE_PATH]; no STATE_PATH means untrained, and those arms must come first. MODE: direct|free|forced
Writes out/NAME/{LABEL-MODE_lcb.jsonl,LABEL-MODE_tools.jsonl,result.json}; a rerun keeps the rows already there."""
import argparse, json, signal, sys
from common import HERE, rows
import sft

TOOL_TOKENS, LCB_TOKENS = 16000, 12000  # per reply; direct answers in SFT scoring had 4000 (public) and 12000 (tools)


def summary(out, key):
    """Solved and reply tokens per solved item, failed tries included."""
    res = {}
    lcb = rows(out / f"{key}_lcb.jsonl")
    if lcb:
        ok, used = sum(r["passed"] for r in lcb), sum(r["out_tokens"] for r in lcb)
        res["lcb"] = {"solved": ok, "n": len(lcb), "thought": sum(bool(r.get("thought")) for r in lcb), "tokens_per_solved": round(used / ok) if ok else None}
    tools = rows(out / f"{key}_tools.jsonl")
    if tools:
        ok, used = sum(r["solved"] for r in tools), sum(r["usage"].get("completion_tokens", 0) for r in tools)
        res["tools"] = {"solved": ok, "n": len(tools), "first_try": sum(r["first_try"] for r in tools), "tokens_per_solved": round(used / ok) if ok else None}
    return res


def main():
    p = argparse.ArgumentParser()
    p.add_argument("name"), p.add_argument("arms", nargs="+")
    p.add_argument("--lcb", type=int, default=100), p.add_argument("--tool-n", type=int, default=3)
    p.add_argument("--no-tools", action="store_true")
    a = p.parse_args()
    arms = [(x.split(":", 2) + [None])[:3] for x in a.arms]
    assert all(m in ("direct", "free", "forced") for _, m, _ in arms), "mode"
    assert not any(s is None and any(e[2] for e in arms[:i]) for i, (_, _, s) in enumerate(arms)), "untrained arms first"
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # so the free slot is released
    from fw import DirectRenderer, Run
    import toolbench
    sft.DirectRenderer = DirectRenderer
    out = HERE / "out" / a.name
    out.mkdir(parents=True, exist_ok=True)
    result, samplers, loaded = {}, {}, None
    with Run("inkling", 32) as run:
        for label, mode, state in arms:
            if state not in samplers:
                if state:
                    run.client.load_state_with_optimizer(state).result()
                samplers[state] = run.sampler(f"think-{label}")[1]
            sampler, key = samplers[state], f"{label}-{mode}"
            if a.lcb:
                sft.score_lcb(run, f"{key}_lcb", sampler, out, a.lcb, "blood", True, mode, LCB_TOKENS)
            if not a.no_tools:
                toolbench.bench(sft.tool_chat(run, sampler, mode, TOOL_TOKENS), out / f"{key}_tools.jsonl",
                                toolbench.SPLIT["dev"], a.tool_n, 10, guide=True)
            result[key] = {"state": state, **summary(out, key)}
            (out / "result.json").write_text(json.dumps(result, indent=1))
            print(key, result[key], flush=True)


if __name__ == "__main__":
    main()
