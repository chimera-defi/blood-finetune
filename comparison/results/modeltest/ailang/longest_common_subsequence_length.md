```ailang
module sol

import std/string (chars)
import std/list (map, foldl, zip, mapAccumL, last)
import std/math (maxInt)
import std/option (Some, None)

pure func cell(c: string, state: (int, int), item: (string, int)) -> (int, (int, int)) {
  let (diag, left) = state
  let (ch, up) = item
  let v = if ch == c then diag + 1 else maxInt(up, left)
  (v, (up, v))
}

pure func nextRow(c: string, bs: [string], prev: [int]) -> [int] {
  let (row, _) = mapAccumL(\s p. cell(c, s, p), (0, 0), zip(bs, prev))
  row
}

export func longest_common_subsequence_length(a: string, b: string) -> int {
  let bs = chars(b)
  let zeros = map(\x. 0, bs)
  let final_row = foldl(\row c. nextRow(c, bs, row), zeros, chars(a))
  match last(final_row) {
    Some(n) => n,
    None => 0
  }
}
```