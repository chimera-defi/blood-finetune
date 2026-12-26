```ailang
module sol

import std/list (nth, findIndex)
import std/option (Option, Some, None)

pure func cell(board: [int], i: int) -> int =
  match nth(board, i) {
    Some(v) => v,
    None => -1
  }

pure func line_gap(board: [int], mark: int, a: int, b: int, c: int) -> int {
  let x = cell(board, a)
  let y = cell(board, b)
  let z = cell(board, c)
  if x == 0 && y == mark && z == mark then a
  else if y == 0 && x == mark && z == mark then b
  else if z == 0 && x == mark && y == mark then c
  else -1
}

pure func first_gap(board: [int], mark: int, lines: [(int, int, int)]) -> int =
  match lines {
    [] => -1,
    line :: rest => {
      let (a, b, c) = line
      let i = line_gap(board, mark, a, b, c)
      if i >= 0 then i else first_gap(board, mark, rest)
    }
  }

export func best_move(board: [int], mark: int) -> int {
  let lines = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6)
  ]
  let win = first_gap(board, mark, lines)
  if win >= 0 then win
  else {
    let block = first_gap(board, 3 - mark, lines)
    if block >= 0 then block
    else match findIndex(\v. v == 0, board) {
      Some(i) => i,
      None => -1
    }
  }
}
```