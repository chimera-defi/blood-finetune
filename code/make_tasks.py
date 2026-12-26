#!/usr/bin/env python3
"""Write Blood tasks with hidden tests. Topics, not tasks, are split, so the test split shares no topic with training.

algo:  a model writes the English spec and a Python reference; expected values come from running the Python.
blood: Blood-only features. A model with the guide writes spec, solution and tests; kept only if the compiler passes them.
"""
import concurrent.futures as cf, json, pathlib, random, re, subprocess, sys, tempfile
from api import Stop, chat, json_of, spent
from judge import Judge, extract

HERE = pathlib.Path(__file__).resolve().parent
GUIDE = HERE / "data" / "GUIDE.md"  # SKILL.md plus `blood guide` topics, both 0.0.22
ALGO_TEST = """run-length encoding|roman numerals|matrix rotation and spiral order|balanced brackets|interval merging|Levenshtein and edit scripts|bank ledger replay|text justification and wrapping|calendar date arithmetic|binary search variants|graph shortest paths on adjacency lists|knapsack and subset sums|word frequency reports|bit counting and masks|tokenizing arithmetic expressions|string similarity and prefixes|moving averages and windows over integers|tic-tac-toe and board checks|unit and duration formatting|top-k and ranking with ties"""
ALGO_TRAIN = """list filtering and partitioning|string reversal and palindromes|prime numbers and factorization|greatest common divisor and fractions|sorting by custom keys|grouping records by key|duplicate detection|caesar and substitution ciphers|binary and hex conversion|matrix addition and transpose|two-pointer problems|prefix sums|stack machines|queue simulation|coin change|longest increasing runs|anagram grouping|CSV line splitting|key=value config parsing|URL and path splitting|title case and slug making|number formatting with separators|inventory counts|vote tallying|grade averages in integer math|temperature logs min and max|binary tree stored in arrays|connected components on edge lists|topological ordering|flood fill on grids|game of life|pascal triangle|fibonacci-like recurrences|checksum and luhn|base64-like chunking|version number comparison|range summarizing|set operations on lists|zipping and interleaving lists|rotating and chunking lists|majority element and modes|maximum subarray|stock profit|scheduling meetings count|parsing integers safely|optional lookup results|character classification counts|vowel and consonant transforms|line diffing|bracket depth|happy numbers and digit sums|collatz steps|perfect squares and integer roots|lexicographic permutations|combinations of small lists|robot moves on a grid|elevator simulation|shopping cart totals with discounts|time of day arithmetic|sparse vectors"""
BLOOD_TEST = """typed failures carrying data and catching them|reading and writing files through std.sys.Fs tested with MemFs|enums with payloads and exhaustive match|deriving and using std.Json|generic functions with trait bounds|mut parameters and in-place updates|std.bytes.Bytes builders|defer and errdefer cleanup"""
BLOOD_TRAIN = """returning Option and using ?? and let-else|fails with several error types|converting errors between types|std.sys.Clock with Clock.Test|std.sys.Stdio with Stdio.Capture|structs with impl methods|traits with several implementations|move parameters and ownership transfer|std.mem.take and replace|closures passed to functions|sort_by with custom ordering|Map with struct values|Set operations|string interpolation and building|std.num parsing with fallbacks|slices and views|recursive enums or trees|iterating with index and ranges|wrapping arithmetic with @overflow|loop with continue values|state machines with enums|deriving Copy and Eq|random values with Random.Fixed|providing several fakes at once|command line argument handling|property tests with std.Tape|parsing text into structs with failures|requires and ensures contracts"""
TYPES = re.compile(r"^(i64|u64|bool|str|Vec<(.+)>|Option<(.+)>)$")

ALGO = """Write {n} small programming tasks about: {topic}.
Return only a JSON array. Each item:
{{"name": snake_case function name, "spec": exact plain-English behaviour, 2 to 6 sentences, covering every edge case, naming no programming language,
"params": [[name, type], ...], "ret": type, "python": a complete Python 3 function with that name and those parameters, "inputs": 8 argument lists including edge cases}}
Types: i64, u64, bool, str, Vec<T>, Option<T> (None in Python). No floats, maps or tuples. u64 is never negative; no result may leave 64 bits.
Vary the difficulty from easy to moderately hard (10 to 40 lines). The Python must be deterministic and never raise on the inputs."""

BLOOD = """You write tasks that teach the Blood language. Here is its guide:
<guide>
{guide}
</guide>
Things writers often get wrong:
- There is no `let mut`; write `let`. No semicolons are needed.
- Inside a test: `assert a == b`. Compare Options and Vecs directly. Build a Vec argument as `let v: Vec<Dock> = [..]` first.
- Name the enum in full unless the type is already known: `Status.Open {{ id: 1 }}`; in `catch` arms always `RentError.Late {{ days }} => ..`.
- Checking a failure in a test: `assert try {{ let _ = rent(b, 9)?; false }} catch {{ RentError.Late {{ days }} => days == 9, _ => false }}`
- Fakes: `provide {{ std.sys.MemFs }} {{ ... }}` around the calls; closures cannot be stored in a local.

Write ONE task about: {topic}. Variation {k}: use a fresh everyday scenario.
Reply with exactly three parts:
SPEC:
plain English for someone who has to write the module without seeing your solution. Give the exact Blood signature of every public function, struct (with fields), enum, trait and service it must define, and every rule the tests rely on.
SOLUTION:
```blood
the module, no namespace line, no tests
```
TESTS:
```blood
4 to 7 top-level test blocks that call the module by bare name, no namespace line
```"""


def typed_ok(t):
    m = TYPES.match(t)
    return bool(m) and all(typed_ok(x) for x in (m[2], m[3]) if x)


def lit(v, t):
    if t.startswith("Option<"):
        return ".None" if v is None else f".Some({lit(v, t[7:-1])})"
    if t.startswith("Vec<"):
        return "[" + ", ".join(lit(x, t[4:-1]) for x in list(v)) + "]"
    if t == "bool":
        assert isinstance(v, bool)
        return "true" if v else "false"
    if t == "str":
        assert isinstance(v, str)
        s = v.replace("\\", "\\\\").replace('"', '\\"').replace("$", "$$").replace("\n", "\\n").replace("\t", "\\t").replace("\r", "\\r")
        assert all(ord(c) >= 32 for c in s)
        return f'"{s}"'
    assert isinstance(v, int) and not isinstance(v, bool)
    assert (0 <= v < 2**64) if t == "u64" else (-(2**63) < v < 2**63)
    return str(v)


def run_python(src, name, inputs):
    code = src + f"\nimport json,sys\nI=json.loads(sys.stdin.read())\nimport copy\nprint(json.dumps([{name}(*copy.deepcopy(a)) for a in I]))"
    p = subprocess.run(["bwrap", "--ro-bind", "/usr", "/usr", "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
                        "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--unshare-all", "--die-with-parent",
                        "/usr/bin/python3", "-I", "-c", code], input=json.dumps(inputs), capture_output=True, text=True, timeout=10)
    if p.returncode:
        raise ValueError(p.stderr[-200:])
    return json.loads(p.stdout.strip().split("\n")[-1])


CHECK = """For each numbered task write a Python 3 function that follows the text exactly. Return only a JSON array of strings, one complete function per task, in order.
{tasks}"""


def ask_json(model, prompt, temp):
    for turn in range(3):
        text, _ = chat(model, [{"role": "user", "content": prompt}], 16000, temp + 0.1 * turn)
        try:
            return json_of(text)
        except ValueError:
            pass
    raise ValueError("no valid JSON in 3 tries")


def agree(rows):
    """Keep a task only if a different model, reading only the text, gets the same outputs: weeds out vague specs and wrong references."""
    if not rows:
        return [], []
    answers = ask_json("glm-5.3-flash", CHECK.format(tasks="\n\n".join(f"{i + 1}. {r['prompt']}" for i, r in enumerate(rows))), 0.0)
    keep, why = [], []
    for r, src in zip(rows, answers):
        try:
            ok = run_python(src, r["name"], r["inputs"]) == r.pop("outs")
        except Exception:
            ok = False
        keep.append(r) if ok else why.append("models disagree: " + r["name"])
    return keep, why


def algo_tasks(topic, n):
    items = ask_json("deepseek-flash", ALGO.format(n=n, topic=topic), 0.8)
    out, why = [], []
    for t in items:
        try:
            types = [p[1] for p in t["params"]] + [t["ret"]]
            assert re.fullmatch(r"[a-z][a-z0-9_]*", t["name"]) and all(map(typed_ok, types)), "types"
            outs = run_python(t["python"], t["name"], t["inputs"])
            seen, tests = set(), []
            for a, o in zip(t["inputs"], outs):
                call = f'{t["name"]}({", ".join(lit(x, p[1]) for x, p in zip(a, t["params"]))})'
                if call in seen:
                    continue
                seen.add(call)
                tests.append(f'test "case {len(tests)}" {{ assert {call} == {lit(o, t["ret"])} }}')
            assert len(tests) >= 5 and len({json.dumps(o) for o in outs}) >= 3, "too few distinct cases"
            sig = f'pub fn {t["name"]}({", ".join(f"{a}: {b}" for a, b in t["params"])}) -> {t["ret"]}'
            out.append({"kind": "algo", "topic": topic, "name": t["name"], "prompt": f'{t["spec"]}\n\nWrite exactly this function:\n{sig}', "tests": "\n".join(tests), "python": t["python"], "inputs": t["inputs"], "outs": outs})
        except Exception as e:
            why.append(f"{type(e).__name__}: {str(e)[:80]}")
    keep, more = agree(out)
    return keep, why + more


def parts(text):
    m = re.search(r"SPEC:?\**\s*(.*?)\n\W*SOLUTION:?.*?```\w*\n(.*?)```.*?TESTS:?.*?```\w*\n(.*?)```", text, re.S)
    return [x.strip() for x in m.groups()] if m else None


def blood_task(topic, k, judge):
    msgs = [{"role": "user", "content": BLOOD.format(guide=GUIDE.read_text(), topic=topic, k=k)}]
    for turn in range(6):
        text, _ = chat("deepseek-flash", msgs, 12000, 0.7 if turn == 0 else 0.2)
        p = parts(text)
        if p:
            r = judge.judge(p[1], p[2])
            if r["passed"] and r["n_tests"] >= 3:
                return [{"kind": "blood", "topic": topic, "name": f"{topic} {k}", "prompt": p[0], "tests": p[2], "solution": p[1], "turns": turn + 1}], []
        diag = r["diag"] if p else "the three parts were not found"
        msgs += [{"role": "assistant", "content": text}, {"role": "user", "content": f"The compiler said:\n{diag}\nReply again with all three corrected parts."}]
    return [], ["never compiled"]


def main():
    out = HERE / "data" / "tasks.jsonl"
    done = {(json.loads(l)["topic"], json.loads(l)["batch"]) for l in out.open()} if out.exists() else set()
    small = "--small" in sys.argv
    jobs = []
    for split, topics in (("test", ALGO_TEST), ("train", ALGO_TRAIN)):
        jobs += [("algo", split, t, 0) for t in topics.split("|")]
    for split, topics in (("test", BLOOD_TEST), ("train", BLOOD_TRAIN)):
        jobs += [("blood", split, t, k) for t in topics.split("|") for k in range(5 if split == "test" else 3)]
    jobs = [j for j in jobs if (j[2], j[3]) not in done]
    random.Random(1).shuffle(jobs)
    jobs.sort(key=lambda j: j[1] != "test")  # held-out tasks first, so baselines can start early
    if small:
        jobs = [j for j in jobs if j[0] == "algo"][:2] + [j for j in jobs if j[0] == "blood"][:2]
    drops = 0
    with tempfile.TemporaryDirectory(dir=HERE / "data") as td, cf.ThreadPoolExecutor(2) as ex, out.open("a") as f:
        judge = Judge(td, 2)
        fut = {ex.submit(algo_tasks, t, 6) if kind == "algo" else ex.submit(blood_task, t, k, judge): (split, t, k) for kind, split, t, k in jobs}
        for x in cf.as_completed(fut):
            split, t, k = fut[x]
            try:
                rows, why = x.result()
            except Stop as e:
                print("STOP", e, flush=True)
                ex.shutdown(cancel_futures=True)
                return 1
            except Exception as e:
                rows, why = [], [f"batch: {type(e).__name__} {str(e)[:100]}"]
            drops += len(why)
            for r in rows:
                f.write(json.dumps({**r, "split": split, "batch": k}, ensure_ascii=False) + "\n")
            f.flush()
            print(split, t, k, "kept", len(rows), "dropped", why, flush=True)
    print("dropped", drops, spent)


if __name__ == "__main__":
    sys.exit(main())
