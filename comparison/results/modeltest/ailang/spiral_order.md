```ailang
module sol

import std/list (map, flatMap, range, reverse, take, foldl, length)
import std/math (minInt)
import std/array as A

pure func rings(cells: A.Array[int], w: int, top: int, bot: int, left: int, right: int, acc: [[int]]) -> [[int]] =
  if top > bot || left > right then reverse(acc)
  else {
    let upper = map(\c. A.get(cells, top * w + c), range(left, right + 1))
    let east = map(\r. A.get(cells, r * w + right), range(top + 1, bot + 1))
    let lower = if bot > top then map(\c. A.get(cells, bot * w + c), reverse(range(left, right))) else []
    let west = if right > left then map(\r. A.get(cells, r * w + left), reverse(range(top + 1, bot))) else []
    let next = west :: lower :: east :: upper :: []
    let ring = flatMap(\s. s, reverse(next))
    rings(cells, w, top + 1, bot - 1, left + 1, right - 1, ring :: acc)
  }

export func spiral_order(matrix: [[int]]) -> [int] =
  match matrix {
    [] => [],
    first :: rest => {
      let w = foldl(\acc row. minInt(acc, length(row)), length(first), rest)
      if w == 0 then []
      else {
        let cells = A.fromList(flatMap(\row. take(w, row), matrix))
        flatMap(\s. s, rings(cells, w, 0, length(matrix) - 1, 0, w - 1, []))
      }
    }
  }
```