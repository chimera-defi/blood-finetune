#!/usr/bin/env python3
"""Download every public Blood repo listed by Blood Watch (data/refs/blood-watch/repos.csv) at its indexed commit.
Keeps only .blood text, one data/corpus/OWNER__REPO.jsonl.gz per repo (path, text, licence). One download at a time, resumes,
stops on 403/429. Nothing downloaded is ever run here. The unrelated jkindrix/blood is skipped."""
import csv, gzip, json, pathlib, re, sys, tarfile, time, urllib.error, urllib.request
from common import DATA

OUT = DATA / "corpus"
MAX_FILE = 400_000


def listed():
    """The repos to fetch: Blood Watch's csv, else the committed data/repos.tsv (same columns, three of them), for boxes."""
    full = DATA / "refs/blood-watch/repos.csv"
    rows = csv.DictReader(full.open()) if full.exists() else csv.DictReader((DATA / "repos.tsv").open(), delimiter="\t")
    return [r for r in rows if r["repository"] != "jkindrix/blood"]


def main(only=None):
    """only: set of OWNER__REPO names to fetch; default all."""
    OUT.mkdir(parents=True, exist_ok=True)
    repos = [r for r in listed() if only is None or r["repository"].replace("/", "__") in only]
    failed = 0
    for i, r in enumerate(repos):
        name, commit = r["repository"], r["commit"]
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", name) or not re.fullmatch(r"[0-9a-f]{7,40}", commit):
            print("skip", name, flush=True)
            continue
        dest = OUT / (name.replace("/", "__") + ".jsonl.gz")
        if dest.exists():
            continue
        tmp, n = dest.with_suffix(".part"), 0
        try:
            req = urllib.request.Request(f"https://codeload.github.com/{name}/tar.gz/{commit}", headers={"User-Agent": "corpus-fetch"})
            with urllib.request.urlopen(req, timeout=120) as resp, tarfile.open(fileobj=resp, mode="r|gz") as tar, gzip.open(tmp, "wt") as f:
                for m in tar:
                    if m.isreg() and m.name.endswith(".blood") and m.size <= MAX_FILE:
                        text = tar.extractfile(m).read().decode("utf-8", "replace")
                        f.write(json.dumps({"path": m.name.split("/", 1)[-1], "text": text, "license": r["license"]}) + "\n")
                        n += 1
            tmp.rename(dest)
        except urllib.error.HTTPError as e:
            print("HTTP", e.code, name, flush=True)
            if e.code in (403, 429):
                return 1
            failed += 1
        except Exception as e:
            print("ERR", name, type(e).__name__, str(e)[:100], flush=True)
            failed += 1
        if i % 25 == 0:
            print(i, name, n, "files", flush=True)
        time.sleep(1.5)
    print("done", len(list(OUT.glob("*.jsonl.gz"))), "repos,", failed, "failed", flush=True)


if __name__ == "__main__":
    sys.exit(main())
