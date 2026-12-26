```ailang
module sol

import std/list (reverse, filterMap, find)
import std/option (Option, Some, None)

-- Unsigned 64-bit "less than": flip the sign bit and compare as signed.
pure func ult(a: int, b: int) -> bool =
  (a ^ 0x8000000000000000) < (b ^ 0x8000000000000000)

-- Merge two state lists sorted by unsigned weight, keeping the best value per weight.
pure func merge(a: [(int, int)], b: [(int, int)], acc: [(int, int)]) -> [(int, int)] =
  match a {
    [] => prepend(acc, b),
    x :: xs => match b {
      [] => prepend(acc, a),
      y :: ys => {
        let (wa, va) = x
        let (wb, vb) = y
        if wa == wb then merge(xs, ys, (wa, if ult(va, vb) then vb else va) :: acc)
        else if ult(wa, wb) then merge(xs, b, x :: acc)
        else merge(a, ys, y :: acc)
      }
    }
  }

pure func prepend(rev: [(int, int)], rest: [(int, int)]) -> [(int, int)] =
  match rev {
    [] => rest,
    x :: xs => prepend(xs, x :: rest)
  }

-- States reachable by adding item (w, v) without exceeding the capacity.
pure func shift(states: [(int, int)], w: int, v: int, cap: int) -> [(int, int)] =
  filterMap(\p. {
    let (s, total) = p
    if ult(cap - s, w) then None else Some((s + w, total + v))
  }, states)

pure func go(weights: [int], values: [int], cap: int, states: [(int, int)]) -> [(int, int)] =
  match weights {
    [] => states,
    w :: ws => match values {
      [] => states,
      v :: vs => go(ws, vs, cap, merge(states, shift(states, w, v, cap), []))
    }
  }

export func knapsack_01_max_value_exact(weights: [int], values: [int], capacity: int) -> Option[int] {
  let states = go(weights, values, capacity, [(0, 0)])
  match find(\p. { let (s, _) = p; s == capacity }, states) {
    Some(p) => {
      let (_, best) = p
      Some(best)
    },
    None => None
  }
}
```