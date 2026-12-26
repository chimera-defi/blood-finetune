```ailang
module sol

import std/list (length, reverse, all, map, filterMap, head)
import std/option (Option, Some, None)

pure func tailOrEmpty(row: [int]) -> [int] =
  match row {
    [] => [],
    _ :: rest => rest
  }

pure func transposeRows(m: [[int]]) -> [[int]] =
  match m {
    [] => [],
    first :: _ => match first {
      [] => [],
      _ :: _ => filterMap(\row. head(row), m) :: transposeRows(map(\row. tailOrEmpty(row), m))
    }
  }

pure func rotateTimes(m: [[int]], times: int) -> [[int]] =
  if times == 0 then m
  else rotateTimes(transposeRows(reverse(m)), times - 1)

export func rotate_square_k(matrix: [[int]], k: int) -> [[int]] {
  let n = length(matrix)
  if all(\row. length(row) == n, matrix)
  then rotateTimes(matrix, ((k % 4) + 4) % 4)
  else []
}
```