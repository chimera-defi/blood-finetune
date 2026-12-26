#!/usr/bin/env python3
"""Teacher answers for the training tasks: written with the guide, repaired from compiler errors, kept only when every test passes.
Writes data/solved.jsonl: {id, code, tries: [{code, diag}]}. Resumes. Never reads the test split."""
import concurrent.futures as cf, json, sys, tempfile
from api import Stop, chat, spent
from common import DATA, ask, rows, tasks
from judge import Judge, extract

OUT = DATA / "solved.jsonl"


def solve(task, judge, turns=5):
    msgs, tries = [{"role": "user", "content": ask(task, guide=True)}], []
    for t in range(turns):
        text, _ = chat("deepseek-flash", msgs, 10000, 0.2)
        code = extract(text)
        r = judge.judge(code, task["tests"])
        if r["passed"]:
            return {"id": task["id"], "code": code, "tries": tries}
        tries.append({"code": code, "diag": r["diag"]})
        msgs += [{"role": "assistant", "content": text}, {"role": "user", "content": f"The compiler or tests said:\n{r['diag']}\nReply with the whole corrected module."}]
    return {"id": task["id"], "code": None, "tries": tries}


def main():
    done = {r["id"] for r in rows(OUT)}
    todo = [t for t in tasks("train") if t["kind"] == "algo" and t["id"] not in done]
    print("to solve", len(todo), flush=True)
    with tempfile.TemporaryDirectory(dir=DATA, prefix="tmp") as td, cf.ThreadPoolExecutor(2) as ex, OUT.open("a") as f:
        j = Judge(td, 2)
        for x in cf.as_completed([ex.submit(solve, t, j) for t in todo]):
            try:
                r = x.result()
            except Stop as e:
                print("STOP", e, flush=True)
                ex.shutdown(cancel_futures=True)
                return 1
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            f.flush()
            print("ok" if r["code"] else "FAIL", len(r["tries"]), r["id"], flush=True)
    print(spent)


if __name__ == "__main__":
    sys.exit(main())
