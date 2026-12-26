#!/usr/bin/env python3
"""Turn the Blood repo into (doc comment + signature -> body) pairs. usage: corpus.py REPO OUT.jsonl
Functions of 3 to 60 lines, with a doc comment, outside tests. One row per distinct body."""
import json, pathlib, random, re, sys

HEAD = re.compile(r"((?:^[ \t]*///[^\n]*\n)+)((?:^[ \t]*@[^\n]*\n)*)(^[ \t]*(?:pub |priv )?fn [^\n]*?(?:\n[^\n{}]*){0,8}?\{)[ \t]*\n", re.M)


def body_end(src, i):
    """Index after the brace closing the one just before i, skipping strings and comments; None when unsure."""
    depth, n = 1, len(src)
    while i < n:
        c = src[i]
        if c == '"':
            i += 1
            while i < n and src[i] not in '"\n':
                i += 2 if src[i] == "\\" else 1
            if i >= n or src[i] == "\n":
                return None
        elif src.startswith("//", i):
            i = src.find("\n", i)
            if i < 0:
                return None
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if not depth:
                return i + 1
        i += 1


def main(repo, out):
    repo, rows, seen = pathlib.Path(repo), [], set()
    for f in sorted(repo.rglob("*.blood")):
        rel = str(f.relative_to(repo))
        if f.name.endswith("_tests.blood"):
            continue
        src = f.read_text(errors="replace")
        ns = re.search(r"^namespace ([\w.]+)", src, re.M)
        for m in HEAD.finditer(src):
            end = body_end(src, m.end())
            if not end:
                continue
            body = src[m.end():end]
            key = re.sub(r"\s+", "", body)
            if not 3 <= body.count("\n") <= 60 or key in seen or len(body) > 4000:
                continue
            seen.add(key)
            rows.append({"path": rel, "ns": ns[1] if ns else "", "doc": m[1], "sig": m[2] + m[3], "body": body})
    random.Random(1).shuffle(rows)
    with open(out, "w") as h:
        for r in rows:
            h.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("pairs", len(rows), "chars", sum(len(r["body"]) for r in rows))


if __name__ == "__main__":
    main(*sys.argv[1:])
