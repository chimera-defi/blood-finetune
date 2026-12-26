#!/usr/bin/env python3
import argparse
import json
import os
import random

WORDS = [
    "alpha", "bravo", "charlie", "delta", "echo", "foxtrot", "golf", "hotel",
    "india", "juliet", "kilo", "lima", "mike", "november", "oscar", "papa",
    "quebec", "romeo", "sierra", "tango", "uniform", "victor", "whiskey",
    "xray", "yankee", "zulu", "blood", "guard", "bench", "cloud", "model",
    "provider", "call", "request", "token", "stream", "count", "sum", "lane",
]
SEPS = [" ", " ", " ", ", ", ". ", "\n", "\t", ": ", " - ", "; ", "  "]
LANES = ["core", "gpu", "edge", "batch", "api", "worker", "queue", "video"]
NOTES = [
    "ok", 'say "hi"', "café naïve", "你好世界", "quote \\ slash",
    "line one\nline two", "emoji 😀 done", "naïve \"quote\" 日本語",
]


def gen_words(path, scale, rng):
    target = int(20_000_000 * scale)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        written = 0
        while written < target:
            parts = []
            size = 0
            while size < 65536:
                w = rng.choice(WORDS)
                s = rng.choice(SEPS)
                parts.append(w)
                parts.append(s)
                size += len(w) + len(s)
            chunk = "".join(parts)
            fh.write(chunk)
            written += len(chunk)
        if rng.random() < 0.5:
            fh.write("tailword")


def gen_lanes(path, scale, rng):
    target = int(20_000_000 * scale)
    keys = ["ts", "lane", "ok", "ms", "note"]
    ts = 1_700_000_000_000
    written = 0
    with open(path, "w", encoding="utf-8", newline="") as fh:
        while written < target:
            ts += rng.randint(1, 50)
            obj = {
                "ts": ts,
                "lane": rng.choice(LANES),
                "ok": rng.random() < 0.9,
                "ms": rng.randint(1, 5000),
                "note": rng.choice(NOTES),
            }
            order = keys[:]
            rng.shuffle(order)
            line = "{" + ",".join(
                json.dumps(k) + ":" + json.dumps(obj[k], ensure_ascii=False)
                for k in order
            ) + "}\n"
            if rng.random() < 0.002:
                line = rng.choice([
                    "not json\n", '{"lane":"core"\n', '{"ts":1\n', "[]\n",
                    "{\"lane\":\"core\",\"ts\":1,\"ok\":\"yes\",\"ms\":2,\"note\":\"x\"}\n",
                ])
            fh.write(line)
            written += len(line.encode("utf-8"))
    return


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir")
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=1225)
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    rng = random.Random(args.seed)
    gen_words(os.path.join(args.outdir, "words.txt"), args.scale, rng)
    gen_lanes(os.path.join(args.outdir, "lanes.jsonl"), args.scale, rng)


if __name__ == "__main__":
    main()
