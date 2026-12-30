"""Shared task loading, prompt text and scoring, so every model sees the same words and the same judge."""
import functools, json, os, pathlib, re, subprocess

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
BLOOD_VERSION = "0.0.24"  # the compiler behind every score; a new release is a change to this line
BLOOD = pathlib.Path(os.environ.get("BLOOD_BIN") or pathlib.Path.home() / ".blood" / "toolchains" / f"v{BLOOD_VERSION}" / "blood")
CALLS = int(os.environ.get("FW_CALLS", "2"))  # model calls at once; 1 when two jobs share the 2-call limit
ASK = """Write this in Blood, the systems programming language (compiler 0.0.22).
Reply with one fenced ```blood code block holding the complete module: no namespace line, no tests, no main.

{task}"""


@functools.cache
def compiler():
    """Version of the compiler in use, for result files."""
    return subprocess.run([str(BLOOD), "--version"], capture_output=True, text=True).stdout.split()[1]


def rows(path):
    p = pathlib.Path(path)
    return [json.loads(l) for l in p.open()] if p.exists() else []


def grams(text, n=8):
    w = re.findall(r"\w+", text.lower())
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def tasks(split):
    """Tasks of one split. Training drops any task sharing a name, or a fifth of its 8-word runs, with a test task."""
    all_ = rows(DATA / "tasks.jsonl")
    for r in all_:
        r["id"] = f"{r['topic']}|{r['batch']}|{r['name']}"
    test = {r["id"]: r for r in all_ if r["split"] == "test"}
    if split == "test":
        return list(test.values())
    held = list(test.values()) + rows(DATA / "sealed.jsonl")  # the sealed set is kept out of training too
    names, seen = {r["name"] for r in held}, set().union(*(grams(r["prompt"]) for r in held))
    out = {}
    for r in all_:
        g = grams(r["prompt"])
        if r["split"] == "train" and r["name"] not in names and len(g & seen) <= 0.2 * max(1, len(g)):
            out[r["id"]] = r
    return list(out.values())


def ask(task, guide=False):
    q = ASK.format(task=task["prompt"])
    return (f"Guide to Blood:\n<guide>\n{(DATA / 'GUIDE.md').read_text()}\n</guide>\n\n" if guide else "") + q


def table(res):
    """{kind: (passed, compiled, n)} plus 'all'."""
    out = {}
    for r in res:
        for k in (r["kind"], "all"):
            p, c, n = out.get(k, (0, 0, 0))
            out[k] = (p + r["passed"], c + r["compiled"], n + 1)
    return out
