#!/usr/bin/env python3
"""Score a hosted model on the held-out tasks: eval.py MODEL [--guide] [--n N]. One try, no repair. Resumes.
Writes data/eval/MODEL[-guide].jsonl"""
import concurrent.futures as cf, json, sys, tempfile
from api import Stop, chat, spent
from common import DATA, ask, compiler, rows, table, tasks
from judge import Judge, extract

LIMIT = 64000  # tokens for one answer, thinking included


def main():
    model, guide = sys.argv[1], "--guide" in sys.argv
    n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else None
    out = DATA / "eval" / f"{model}{'-guide' if guide else ''}.jsonl"
    out.parent.mkdir(exist_ok=True)
    done = {r["id"] for r in rows(out)}
    todo = [t for t in tasks("test")[:n] if t["id"] not in done]

    def one(t, j):
        text, u = chat(model, [{"role": "user", "content": ask(t, guide)}], LIMIT, 0.0)
        code = extract(text)
        return {"id": t["id"], "kind": t["kind"], **j.judge(code, t["tests"]), "code": code, "out_tokens": u.get("completion_tokens")}

    with tempfile.TemporaryDirectory(dir=DATA, prefix="tmp") as td, cf.ThreadPoolExecutor(2) as ex, out.open("a") as f:
        j = Judge(td, 2)
        for x in cf.as_completed([ex.submit(one, t, j) for t in todo]):
            try:
                f.write(json.dumps({**x.result(), "blood": compiler()}, ensure_ascii=False) + "\n")
                f.flush()
            except Stop as e:
                print("STOP", e, flush=True)
                ex.shutdown(cancel_futures=True)
                return 1
    print(out.stem, "passed/compiled/n", table(rows(out)), spent, flush=True)


if __name__ == "__main__":
    sys.exit(main())
