```ailang
module sol

import std/string (chars)
import std/list (foldl, range, reverse, length, last)
import std/math (minInt)
import std/option (Option, Some, None)

pure func cell(c: string, st: ([int], int, [int]), d: string) -> ([int], int, [int]) {
  let (prev, left, acc) = st
  match prev {
    diag :: rest => match rest {
      up :: _ => {
        let cost = if c == d then 0 else 1
        let v = minInt(diag + cost, minInt(up + 1, left + 1))
        (rest, v, v :: acc)
      },
      [] => (prev, left, acc)
    },
    [] => (prev, left, acc)
  }
}

pure func nextRow(bs: [string], st: ([int], int), c: string) -> ([int], int) {
  let (prev, i) = st
  let n = i + 1
  let (_, _, acc) = foldl(\s d. cell(c, s, d), (prev, n, [n]), bs)
  (reverse(acc), n)
}

export func edit_distance(a: string, b: string) -> int {
  let bs = chars(b)
  let first = range(0, length(bs) + 1)
  let (row, _) = foldl(\st c. nextRow(bs, st, c), (first, 0), chars(a))
  match last(row) {
    Some(v) => v,
    None => 0
  }
}
```