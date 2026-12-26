"""Inputs and right answers for each speed program. run.py checks every build against these before timing."""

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
