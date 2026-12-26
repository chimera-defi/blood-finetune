#!/usr/bin/env python3
import os
import subprocess
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
BIN = BASE / "bin"
ALL_PROGRAMS = ["startup", "primes", "words", "lanes"]
C_PROGRAMS = ["startup", "primes", "words"]


def ensure_c_binaries(quiet=False):
    BIN.mkdir(parents=True, exist_ok=True)
    for name in C_PROGRAMS:
        src = BASE / "c" / f"{name}.c"
        out = BIN / f"c-{name}"
        if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
            continue
        if not quiet:
            print(f"compiling c/{name}.c -> bin/c-{name}")
        subprocess.run(
            ["gcc", "-O2", "-o", str(out), str(src)],
            check=True,
        )


def discover_programs():
    entries = {}
    missing_blood = []
    for name in ALL_PROGRAMS:
        langs = {}
        langs["python"] = {
            "argv": lambda n=name: [sys.executable, str(BASE / "python" / f"{n}.py")],
            "size_path": BASE / "python" / f"{name}.py",
        }
        langs["node"] = {
            "argv": lambda n=name: ["node", str(BASE / "node" / f"{n}.mjs")],
            "size_path": BASE / "node" / f"{name}.mjs",
        }
        if name in C_PROGRAMS:
            langs["c"] = {
                "argv": lambda n=name: [str(BIN / f"c-{n}")],
                "size_path": BIN / f"c-{name}",
            }
        blood = BIN / f"blood-{name}"
        if blood.exists():
            langs["blood"] = {
                "argv": lambda p=blood: [str(p)],
                "size_path": blood,
            }
        else:
            missing_blood.append(name)
        entries[name] = langs
    for name in missing_blood:
        print(f"skip blood-{name}: {BIN / ('blood-' + name)} missing")
    return entries


def run_prog(argv, args):
    proc = subprocess.run(argv + args, capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(f"{argv} exited {proc.returncode}: {proc.stderr!r}")
    return proc.stdout


WORDS_CASES = [
    ("empty", b"", b""),
    ("no-trailing-newline", b"alpha beta alpha", b"alpha 2\nbeta 1\n"),
    ("crlf", b"a b\r\nb\r\n", b"b 2\na 1\n"),
    ("tied", b"b a c", b"a 1\nb 1\nc 1\n"),
    ("non-ascii-next-to-letters", "ABCéabc—ABC".encode("utf-8"), b"abc 3\n"),
    ("hand-small", b"Hi hi HI bye, Bye?\n", b"bye 2\nhi 3\n"),
]
WORDS_CASES[-1] = ("hand-small", b"Hi hi HI bye, Bye?\n", b"hi 3\nbye 2\n")

LANES_CASES = [
    (
        "empty",
        b"",
        b"bad 0\n",
    ),
    (
        "invalid-truncated",
        b'{"lane":"x","ok":true,"ms":5,"ts":1,"note":"a"}\nnot json\n{"lane":"x"\n',
        b"x 1 1 5 5\nbad 2\n",
    ),
    (
        "escapes-order-crlf",
        (
            b'{"note":"say \\"hi\\" \\u00e9","ms":7,"ok":false,"lane":"b","ts":2}\r\n'
            b'{"ts":3,"lane":"a","ok":true,"ms":10,"note":"\\u4f60\\u597d"}'
        ),
        b"a 1 1 10 10\nb 1 0 7 7\nbad 0\n",
    ),
    (
        "tied-lanes",
        (
            b'{"ts":1,"lane":"z","ok":true,"ms":1,"note":"a"}\n'
            b'{"ts":2,"lane":"z","ok":true,"ms":3,"note":"b"}\n'
            b'{"ts":3,"lane":"a","ok":false,"ms":4,"note":"c"}\n'
        ),
        b"a 1 0 4 4\nz 2 2 4 3\nbad 0\n",
    ),
]

PRIMES_CASES = [
    ("0", b"0 0\n"),
    ("1", b"0 0\n"),
    ("2", b"0 0\n"),
    ("3", b"1 2\n"),
    ("100", b"25 1060\n"),
]


def check_expected(entries, failures):
    for case_name, content, expected in WORDS_CASES:
        with tempfile.NamedTemporaryFile(delete=False) as tf:
            tf.write(content)
            path = tf.name
        try:
            for lang, spec in entries["words"].items():
                got = run_prog(spec["argv"](), [path])
                if got != expected:
                    failures.append(
                        f"words/{lang}/{case_name}: expected {expected!r}, got {got!r}"
                    )
        finally:
            os.unlink(path)
    for case_name, content, expected in LANES_CASES:
        with tempfile.NamedTemporaryFile(delete=False) as tf:
            tf.write(content)
            path = tf.name
        try:
            for lang, spec in entries["lanes"].items():
                got = run_prog(spec["argv"](), [path])
                if got != expected:
                    failures.append(
                        f"lanes/{lang}/{case_name}: expected {expected!r}, got {got!r}"
                    )
        finally:
            os.unlink(path)
    for arg, expected in PRIMES_CASES:
        for lang, spec in entries["primes"].items():
            got = run_prog(spec["argv"](), [arg])
            if got != expected:
                failures.append(f"primes/{lang}/{arg}: expected {expected!r}, got {got!r}")
    for lang, spec in entries["startup"].items():
        got = run_prog(spec["argv"](), [])
        if got != b"":
            failures.append(f"startup/{lang}: expected b'', got {got!r}")


def check_cross(entries, failures):
    cases = [("startup", None)]
    for arg in ["0", "1", "2", "3", "100", "1000"]:
        cases.append(("primes", arg))
    with tempfile.TemporaryDirectory() as td:
        gen = Path(td) / "gen"
        subprocess.run(
            [sys.executable, str(BASE / "gen.py"), str(gen), "--scale", "0.0005"],
            check=True,
        )
        extra_words = {
            "generated": (gen / "words.txt").read_bytes(),
            "long-tie": (b" ".join(b"w%03d" % i for i in range(40))) * 2,
        }
        extra_lanes = {
            "generated": (gen / "lanes.jsonl").read_bytes(),
        }
        for label, content in extra_words.items():
            p = Path(td) / f"w-{label}.txt"
            p.write_bytes(content)
            cases.append(("words", str(p)))
        for label, content in extra_lanes.items():
            p = Path(td) / f"l-{label}.jsonl"
            p.write_bytes(content)
            cases.append(("lanes", str(p)))
        for prog, arg in cases:
            outputs = {}
            for lang, spec in entries[prog].items():
                args = [] if arg is None else [arg]
                outputs[lang] = run_prog(spec["argv"](), args)
            distinct = set(outputs.values())
            if len(distinct) > 1:
                failures.append(
                    f"cross {prog} {arg!r}: outputs differ: "
                    + ", ".join(f"{k}={v!r}" for k, v in outputs.items())
                )


def main():
    ensure_c_binaries()
    entries = discover_programs()
    failures = []
    check_expected(entries, failures)
    check_cross(entries, failures)
    if failures:
        for f in failures:
            print("FAIL:", f)
        print(f"{len(failures)} failures")
        return 1
    for prog in ALL_PROGRAMS:
        langs = ", ".join(entries[prog].keys())
        print(f"ok {prog}: {langs}")
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
