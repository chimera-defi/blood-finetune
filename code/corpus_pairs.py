#!/usr/bin/env python3
"""Public Blood repos (data/corpus/*.jsonl.gz) -> training pairs in data/public_pairs.jsonl; counts in data/corpus_counts.json.
usage: corpus_pairs.py [--sample N]   (--sample: only measure how many of N random filtered files compile)
       corpus_pairs.py --shard I/N [--repos K] [--deadline SECONDS]   (in a box, see box.sh: fetch that shard, check, extract
           into data/tmp/box/shard-I-of-N.json.gz; --repos K tries only K random repos of the shard)
       corpus_pairs.py --merge SHARD.json.gz...   (shard files -> the same two outputs as a full run)
Corpus text is untrusted data: it is only written to files and type-checked inside judge.py's sandbox (no network).
Reruns are cheap: each repo's compile result is cached in data/tmp/pairs_compile until its download changes."""
import collections, concurrent.futures as cf, gzip, hashlib, json, os, pathlib, random, re, resource, shutil, sys, time, zlib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common, corpus, fetch_corpus, judge

judge.TIMEOUT = 240
judge.MEMORY = int(float(os.environ.get("PAIRS_MEM_GB", 8)) * (1 << 30))
judge.BLOOD = pathlib.Path(os.environ.get("PAIRS_BLOOD", judge.BLOOD))
DEADLINE = [float("inf")]
BUDGET = 300  # seconds of failing-file removal per repo
BIG = 2000  # files; a copy of Blood above this is skipped in a box
os.environ.update(BLOOD_TOOLCHAIN="local", BLOOD_TOOLCHAIN_AUTO="0")
SRC, CACHE, WORK = common.DATA / "corpus", common.DATA / "tmp/pairs_compile", common.DATA / "tmp_pairs"
WORKERS = int(os.environ.get("PAIRS_WORKERS", 2))
UPSTREAM, VERSION, ROUNDS, K = "anomalyco__blood", "10", 40, 64
VENDOR = {"vendor", "vendored", "third_party", "third-party", "thirdparty", "node_modules", ".blood", "target", "dist", "generated", "external"}
TESTS = re.compile(r"(_tests|_spec)\.blood$|(^|/)tests(\.blood$|/)|(^|/)refusals/")
OLD = re.compile(r"^\s*(?:pub\s+)?(?:use|import)\s+[\w\"]|::|\blet\s+mut\b", re.M)


def load(name):
    with gzip.open(SRC / (name + ".jsonl.gz"), "rt") as f:
        return [json.loads(l) for l in f]


def norm(text):
    return [s for s in (" ".join(l.split()) for l in text.split("\n")) if s and not s.startswith("//")]


class Seen:
    """Exact and near duplicate files, in the order they are added."""

    def __init__(self):
        self.exact, self.sketches, self.index = set(), [], collections.defaultdict(list)

    def add(self, key, sk):
        """None and remember the file, or why it is a duplicate."""
        if key in self.exact:
            return "dropped: exact duplicate or empty"
        self.exact.add(key)
        shared = collections.Counter(j for h in sk for j in self.index.get(h, ())[:50])
        if len(sk) >= 8 and any(n >= K // 2 and near(sk, self.sketches[j]) for j, n in shared.most_common(5)):
            return "dropped: near duplicate"
        for h in sk:
            self.index[h].append(len(self.sketches))
        self.sketches.append(sk)


def filter_files(names, count, sigs=None):
    """{repo: {path}} surviving vendored/generated, duplicate and removed-syntax filters. Upstream goes first, so copies drop.
    sigs, if given, collects [repo, path, hash, sketch] per surviving-duplicates file, so a merge can dedupe across shards."""
    keep, seen = collections.defaultdict(set), Seen()
    for name in names:
        for r in load(name):
            count["files downloaded"] += 1
            p, head = pathlib.PurePosixPath(r["path"]), r["text"][:400].lower()
            if p.name in ("package.blood", "workspace.blood"):
                count["manifest files"] += 1
                continue
            if VENDOR & set(p.parts[:-1]) or re.search(r"[._]gen(erated)?\.blood$", p.name) or "@generated" in head or re.search(r"generated.{0,80}do not edit", head, re.S):
                count["dropped: vendored or generated"] += 1
                continue
            lines = norm(r["text"])
            if not lines:
                count["dropped: exact duplicate or empty"] += 1
                continue
            key = hashlib.sha1("\n".join(lines).encode()).hexdigest()
            sk = set(sorted({zlib.crc32("\n".join(lines[i:i + 3]).encode()) for i in range(max(1, len(lines) - 2))})[:K])
            if why := seen.add(key, sk):
                count[why] += 1
                continue
            if sigs is not None:
                sigs.append([name, r["path"], key, sorted(sk)])
            code = re.sub(r'(?s:r(#+)".*?"\1)|"(?:\\.|[^"\\])*"|//[^\n]*', '""', r["text"])  # strings may span lines
            if OLD.search(code):
                count["dropped: removed syntax"] += 1
                continue
            keep[name].add(r["path"])
    count["files left to compile"] = sum(map(len, keep.values()))
    return keep


def near(a, b):
    """Estimated Jaccard of two files' 3-line shingles from their bottom-K sketches is 0.8 or more."""
    u = sorted(a | b)[:K]
    return sum(h in a and h in b for h in u) >= 0.8 * len(u)


def drop_field(s, key):
    """Remove every `key: [...]` or `key: "..."` from a manifest."""
    while m := re.search(rf'\b{key}\s*:\s*("[^"]*"|\.?[\w.]*)\s*', s):
        i, depth = m.end(), 0
        while i < len(s) and (depth or s[i] in "[{"):
            depth += (s[i] in "[{") - (s[i] in "]}")
            i += 1
        s = s[:m.start()] + s[i:].lstrip(", ")
    return s


def uncomment(text):
    return re.sub(r'("[^"\n]*")|//[^\n]*', lambda m: m[1] or "", text)


def manifest(text):
    """A manifest that needs no network: dependencies resolve to workspace members, ceilings come from `needs`."""
    text = uncomment(text)
    text = re.sub(r",?\s*\bsource\s*:\s*\.\w+(\s*\{[^{}]*\})?", "", text)
    for key in ("grants", "test_caps", "caps", "toolchain", "batches", "unloaded", "allow_callbacks"):
        text = drop_field(text, key)
    return text


def packages(files):
    """{package name: (dir, manifest)} for the package.blood files; the shallowest of two same-named ones wins."""
    out = {}
    for path in sorted((p for p in files if p.split("/")[-1] == "package.blood"), key=lambda p: (p.count("/"), p)):
        top = uncomment(files[path])
        for key in ("deps", "test_deps", "grants", "batches"):
            top = drop_field(top, key)
        m = re.search(r'\bname\s*:\s*"([\w.-]+)"', top)
        if m:
            out.setdefault(m[1], (path[:-len("package.blood")], files[path]))
    return out


def layout(rows, up):
    """Workspace {path: text} for one repo plus the upstream packages it names, and the repo paths that are in a package."""
    files = {r["path"]: r["text"] for r in rows if not set(r["path"].split("/")) & {"..", "", ".blood"}}
    own = packages(files)
    if not own:
        ns = collections.Counter(m[1] for t in files.values() for m in [re.search(r"(?m)^namespace (\w+)", t)] if m and m[1] != "std")
        if ns:
            name = ns.most_common(1)[0][0]
            own = {name: ("", f'Package {{ name: "{name}" }}\n')}
    theirs, need, todo = packages(up), {}, [m for _, m in own.values()]
    while todo:
        for dep in re.findall(r'\bDep\s*\{[^{}]*?\bname\s*:\s*"([\w.-]+)"', todo.pop()):
            if dep not in own and dep not in need and dep in theirs:
                need[dep] = theirs[dep]
                todo.append(theirs[dep][1])
    dirs = [d for d, _ in own.values()]
    out, covered = {}, set()
    for path, text in files.items():
        inside = max((d for d in dirs if path.startswith(d)), key=len, default=None)
        if inside is not None and path.split("/")[-1] not in ("package.blood", "workspace.blood"):
            out[path] = text
            covered.add(path)
    for d, m in own.values():
        out[d + "package.blood"] = manifest(m)
    members = [d.rstrip("/") or "." for d in dirs]
    nested = [d for d, _ in theirs.values()]
    for name, (d, m) in need.items():  # upstream's own folder unless the repo uses it, so manifest globs still match
        at = d if not any(p.startswith(d) for p in files) else f"_up/{name}/"
        out[at + "package.blood"] = manifest(m)
        out.update({at + p[len(d):]: t for p, t in up.items() if max((x for x in nested if p.startswith(x)), key=len, default=None) == d
                    and not p.endswith("package.blood") and not TESTS.search(p)})
        members.append(at.rstrip("/"))
    out["workspace.blood"] = f"Workspace {{ members: {json.dumps(members)} }}\n"
    return out, covered


def check(j, d, files):
    """One `blood check` of the files: (ok, [(path or None, reason)])."""
    for old in d.iterdir():
        if old.name != ".blood":
            shutil.rmtree(old) if old.is_dir() else old.unlink()
    for path, text in files.items():
        f = d / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, errors="replace")
    rc, out = j.run(d, "--json", "--all-errors", "check")
    line = next((l for l in out.split("\n") if l.startswith("{")), None)
    if not line:
        oom = re.search(r"out_of_memory|out of memory|memory allocation", out)  # judge.MEMORY caps the compiler
        return False, [(None, "memory limit" if oom else "timeout" if rc == 124 else "compiler crash or no report")]
    r = json.loads(line)
    errs = [x if isinstance(x, str) else json.dumps(x) for x in r.get("diagnostics") or [r.get("message") or r.get("error") or ""]]
    bad = []
    for e in (x.replace(str(d) + "/", "") for x in errs):
        if re.match(r"\[\w+\] warning", e):
            continue
        code = re.match(r"\[\w+\] \w+ (\w+)", e)
        at = re.search(r" at ([\w./+@-]+\.blood):\d+", e)  # else a manifest refusal, which names its file first
        hits = [p for p in ([at[1]] if at else re.findall(r"[\w./+@-]+\.blood", e)) if p in files]
        bad.append((hits[0] if hits else None, code[1] if code else r.get("error") or "other"))
    return bool(r.get("ok")), bad


def settle(j, d, files, budget):
    """Check, drop the files named in errors, repeat until the rest passes. Edits `files`; returns (ok, {path: reason})."""
    why, stop = {}, time.time() + budget
    for _ in range(ROUNDS):
        if time.time() > stop:
            return False, {**{p: "time budget" for p in files}, **why}
        ok, bad = check(j, d, files)
        if ok:
            return True, why
        drop = {}
        dirs = [p[:-len("package.blood")] for p in files if p.split("/")[-1] == "package.blood"]
        for path, reason in bad:
            if path and path.endswith("package.blood"):
                root = path[:-len("package.blood")]
                drop.update({p: "bad package: " + reason for p in files if p != "workspace.blood"
                             and max((x for x in dirs if p.startswith(x)), key=len, default=None) == root})
            elif path and path != "workspace.blood":
                drop[path] = reason
        if not drop:
            reason = bad[0][1] if bad else "unknown"
            return False, {**{p: "whole repo: " + reason for p in files}, **why}
        for p, reason in drop.items():
            files.pop(p, None)
            why.setdefault(p, reason)
        ws = json.loads(files["workspace.blood"].split("members: ")[1].rstrip(" }\n"))
        ws = [m for m in ws if ("" if m == "." else m + "/") + "package.blood" in files]
        files["workspace.blood"] = f"Workspace {{ members: {json.dumps(ws)} }}\n"
    return False, {**{p: "round limit" for p in files}, **why}


def prune_upstream(j, up):
    """Blood's own packages (pkg/) as the repos depend on them, without the files 0.0.22 rejects. Done once."""
    cached = CACHE / "_upstream.json"
    stamp = VERSION + ":" + hashlib.sha1((SRC / (UPSTREAM + ".jsonl.gz")).read_bytes()).hexdigest()
    if not (cached.exists() and (old := json.loads(cached.read_text()))["stamp"] == stamp):
        rows = [{"path": p, "text": t} for p, t in up.items() if p.startswith("pkg/") and not TESTS.search(p)]
        files, _ = layout(rows, {})
        with j.slot() as d:
            ok, why = settle(j, d, files, max(60, min(3600, DEADLINE[0] - time.time())))
        print(f"upstream packages: ok={ok}, {len(why)} files dropped of {len(rows)}", flush=True)
        old = {"stamp": stamp, "keep": sorted(p for p in files if ok and p.startswith("pkg/"))}
        cached.write_text(json.dumps(old))
    keep = set(old["keep"])
    return {p: t for p, t in up.items() if p in keep}


def compile_repo(j, name, up):
    """{"ok": paths that type-check together, "why": {path: first reason}}."""
    stamp = VERSION + ":" + hashlib.sha1((SRC / (name + ".jsonl.gz")).read_bytes()).hexdigest()
    cached = CACHE / (name + ".json")
    if cached.exists() and (old := json.loads(cached.read_text()))["stamp"] == stamp:
        return old
    rows = load(name)
    files, covered = layout(rows, up)
    if time.time() > DEADLINE[0]:
        return {"stamp": stamp, "ok": [], "why": {r["path"]: "not reached before the deadline" for r in rows}}
    why = {r["path"]: "outside any package" for r in rows if r["path"] not in covered}
    ok = False
    if covered:
        with j.slot() as d:
            ok, failed = settle(j, d, files, BUDGET)
            why.update({p: r for p, r in failed.items() if p in covered})
            if ok:  # a file the check never read would pass unseen: plant one error per file and keep those that report it
                mine = sorted(covered & set(files))
                marked = dict(files, **{p: files[p] + f"\nfn zz_canary{i}() -> u64 {{ zz_unbound{i} }}\n" for i, p in enumerate(mine)})
                said = check(j, d, marked)[1]
                seen = {p for p, _ in said}
                lost = said[0][1] if said and not any(seen) else "not read by the check"
                why.update({p: lost for p in mine if p not in seen})
    good = sorted(p for p in covered & set(files) if ok and p not in why)
    why.update({p: "no clean result" for p in covered if p not in why and p not in good})
    res = {"stamp": stamp, "ok": good, "why": why}
    cached.write_text(json.dumps(res))
    return res


def compile_all(names, up):
    CACHE.mkdir(parents=True, exist_ok=True)
    j, out = judge.Judge(WORK, WORKERS), {}
    up = prune_upstream(j, up) if up else up
    with cf.ThreadPoolExecutor(WORKERS) as pool:
        jobs = {pool.submit(compile_repo, j, n, up): n for n in names}
        for job in cf.as_completed(jobs):
            out[jobs[job]] = res = job.result()
            print(f"[{len(out)}/{len(names)}] {jobs[job]}: {len(res['ok'])} ok, {len(res['why'])} not", flush=True)
    return out


def overlaps(fn, text, test, count):
    """Whether a pair shares both a test task's name and a fifth of its 8-word runs."""
    g = common.grams(text)
    named, close = fn in test[0], any(len(g & t) > 0.2 * max(1, len(g)) for t in test[1])
    count["note: shares only a test task's name (kept)"] += named and not close
    count["note: shares only 20% of 8-word runs (kept)"] += close and not named
    count["dropped: overlaps a test task"] += named and close
    return named and close


def test_tasks():
    rows = common.tasks("test")
    return {r["name"] for r in rows}, [common.grams(r["prompt"]) for r in rows]


def pairs(name, good, test, count):
    rows = load(name)
    tests = collections.defaultdict(list)
    for r in rows:
        if r["path"] in good:
            for m in re.finditer(r'(?m)^test "[^"\n]*"[^\n{]*\{', r["text"]):
                end = corpus.body_end(r["text"], m.end())
                if end:
                    block = r["text"][m.start():end]
                    for fn in set(re.findall(r"(\w+)\(", block)):
                        tests[fn].append(block)
    for r in rows:
        if r["path"] not in good or TESTS.search(r["path"]):
            continue
        src = r["text"]
        ns = re.search(r"^namespace ([\w.]+)", src, re.M)
        for m in corpus.HEAD.finditer(src):
            end = corpus.body_end(src, m.end())
            body = src[m.end():end] if end else ""
            if not end or not 3 <= body.count("\n") <= 60:
                continue
            count["documented functions of 3-60 lines"] += 1
            sig = m[2] + m[3]
            fn = re.search(r"\bfn\s+([\w.]+)", m[3])[1].split(".")[-1]
            whole = m[1] + sig + body
            if len(body) > 4000 or len(whole) > 5000:  # about 1,500 tokens
                count["dropped: too long"] += 1
                continue
            if overlaps(fn, whole, test, count):
                continue
            row = {"path": r["path"], "ns": ns[1] if ns else "", "doc": m[1], "sig": sig, "body": body,
                   "repo": name.replace("__", "/"), "license": r["license"]}
            t = [b for b in tests.get(fn, []) if len(b) <= 2000][:3]
            if t:
                row["tests"] = "\n".join(t)
            yield re.sub(r"\s+", "", body), row


def extract(res, keep, test, count):
    by_repo, bodies = collections.defaultdict(list), set()
    for name in res:
        for key, row in pairs(name, keep[name] & set(res[name]["ok"]), test, count):
            if key in bodies:
                count["dropped: same body"] += 1
                continue
            bodies.add(key)
            by_repo[name].append(row)
    return by_repo


def finish(by_repo, count, why):
    """Cap rows per repo, write data/public_pairs.jsonl and data/corpus_counts.json."""
    count["pairs before the per-repo cap"] = sum(map(len, by_repo.values()))
    cap = max(map(len, by_repo.values()), default=0)
    while cap > 1 and cap > 0.05 * sum(min(len(v), cap) for v in by_repo.values()):
        cap -= 1
    out = []
    for name in sorted(by_repo):
        random.Random(1).shuffle(by_repo[name])
        out += by_repo[name][:cap]
    random.Random(1).shuffle(out)
    dest = common.DATA / "public_pairs.jsonl"
    with open(str(dest) + ".part", "w") as h:
        for row in out:
            h.write(json.dumps(row, ensure_ascii=False) + "\n")
    os.replace(str(dest) + ".part", dest)
    count.update({"per-repo cap (rows)": cap, "pairs written": len(out), "pairs with tests": sum("tests" in r for r in out),
                  "repos with pairs": len({r["repo"] for r in out}),
                  "pairs from repos with no licence": sum(not r["license"] for r in out)})
    table = {"counts": dict(count), "files not compiling, by first reason": dict(why.most_common())}
    (common.DATA / "corpus_counts.json").write_text(json.dumps(table, indent=1) + "\n")
    print(json.dumps(table, indent=1))


def shard(spec, limit):
    """Fetch, filter, check and extract shard I of N. Every shard fetches upstream, for packages and duplicates; shard 0 pairs it."""
    i, n = map(int, spec.split("/"))
    every = sorted(r["repository"].replace("/", "__") for r in fetch_corpus.listed())
    mine = [x for x in every if x != UPSTREAM][i::n]
    if limit:
        mine = sorted(random.Random(1).sample(mine, limit - 1))
    t0 = time.time()
    if fetch_corpus.main({UPSTREAM, *mine}):
        sys.exit("fetch stopped on 403/429")
    names = [x for x in [UPSTREAM, *mine] if (SRC / (x + ".jsonl.gz")).exists()]
    fetched = time.time() - t0
    count, sigs = collections.Counter(), []
    keep = filter_files(names, count, sigs)
    up = {r["path"]: r["text"] for r in load(UPSTREAM)}
    # Blood itself (pairs come from corpus.py) and big copies of it do not compile under a box's memory cap: not checked.
    skipped = sorted(x for x, ps in keep.items() if x != UPSTREAM and len(ps) > BIG and 2 * sum(p in up for p in ps) > len(ps))
    for x in skipped:
        print(f"skipped, a copy of Blood: {x} ({len(keep[x])} files)", flush=True)
    for x in [UPSTREAM, *skipped]:
        keep.pop(x, None)
    sigs = [x for x in sigs if x[0] in keep]
    count.update({"repos": len(names) - 1, "repos not fetched": len(mine) + 1 - len(names), "repos skipped as copies of Blood": len(skipped)})
    count["files left to compile"] = sum(map(len, keep.values()))
    res = compile_all([x for x in names if keep.get(x)], up)
    if not json.loads((CACHE / "_upstream.json").read_text())["keep"]:
        print("WARNING: no upstream package type-checked; repos that depend on one cannot pass", flush=True)
    why = collections.Counter(res[x]["why"].get(p, "compiles") for x in res for p in keep[x])
    count["files that compile"] = why.pop("compiles", 0)
    count["files not checked (deadline)"] = why["not reached before the deadline"]
    count["files lost to the memory cap"] = sum(v for k, v in why.items() if k.endswith("memory limit"))
    rows = extract(res, keep, (set(), []), count)
    out = common.DATA / "tmp/box"
    out.mkdir(parents=True, exist_ok=True)
    meta = {"shard": spec, "skipped": skipped, "upstream packages kept": len(json.loads((CACHE / "_upstream.json").read_text())["keep"]),
            "compiler peak MB": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024, "seconds fetching": round(fetched), "seconds total": round(time.time() - t0), "counts": dict(count), "why": dict(why)}
    with gzip.open(out / f"shard-{i}-of-{n}.json.gz", "wt") as h:
        json.dump(dict(meta, files=sigs, pairs=rows), h)
    print(json.dumps(meta))


def merge(paths):
    parts = [json.load(gzip.open(p, "rt")) for p in paths]
    count, why = collections.Counter(), collections.Counter()
    for p in parts:
        count.update({k: v for k, v in p["counts"].items() if not k.startswith(("pairs", "note:"))})
        why.update(p["why"])
    seen, dup = Seen(), set()
    for name, path, key, sk in sorted((f for p in parts for f in p["files"]), key=lambda f: (f[0] != UPSTREAM, f[0])):
        if seen.add(key, set(sk)):
            dup.add((name.replace("__", "/"), path))
    count["files duplicated across shards"] = len(dup)
    count["shards merged"] = len(parts)
    test, by_repo, bodies = test_tasks(), collections.defaultdict(list), set()
    rows = sorted(((n, r) for p in parts for n, rs in p["pairs"].items() for r in rs), key=lambda x: (x[0] != UPSTREAM, x[0]))
    for name, row in rows:
        body = re.sub(r"\s+", "", row["body"])
        fn = re.search(r"\bfn\s+([\w.]+)", row["sig"])[1].split(".")[-1]
        if (row["repo"], row["path"]) in dup:
            count["dropped: pair from a cross-shard duplicate"] += 1
        elif body in bodies:
            count["dropped: same body"] += 1
        elif not overlaps(fn, row["doc"] + row["sig"] + row["body"], test, count):
            bodies.add(body)
            by_repo[name].append(row)
    finish(by_repo, count, why)


def opt(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


def main():
    if "--merge" in sys.argv:
        return merge(sys.argv[sys.argv.index("--merge") + 1:])
    if opt("--deadline"):
        DEADLINE[0] = time.time() + float(opt("--deadline"))
    if opt("--shard"):
        return shard(opt("--shard"), int(opt("--repos") or 0))
    names = sorted((p.name[:-9] for p in SRC.glob("*.jsonl.gz")), key=lambda n: (n != UPSTREAM, n))
    count = collections.Counter(repos=len(names))
    keep = filter_files(names, count)
    up = {r["path"]: r["text"] for r in load(UPSTREAM)} if UPSTREAM in names else {}
    if "--sample" in sys.argv:
        every = sorted((n, p) for n, ps in keep.items() for p in ps)
        picked = random.Random(1).sample(every, int(sys.argv[sys.argv.index("--sample") + 1]))
        res = compile_all(sorted({n for n, _ in picked}), up)
        why = collections.Counter(res[n]["why"].get(p, "compiles") for n, p in picked)
        print(f"sample of {len(picked)} files from {len(res)} repos: {why['compiles']} compile; {dict(why.most_common())}")
        return
    res = compile_all([n for n in names if keep.get(n)], up)
    why = collections.Counter(res[n]["why"].get(p, "compiles") for n in res for p in keep[n])
    count["files that compile"] = why.pop("compiles", 0)
    finish(extract(res, keep, test_tasks(), count), count, why)


if __name__ == "__main__":
    main()
