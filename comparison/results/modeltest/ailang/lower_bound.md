```ailang
module sol

import std/list (length, nth)
import std/option (Option, Some, None)

pure func search(arr: [int], target: int, lo: int, hi: int) -> int =
  if lo >= hi then lo
  else {
    let mid = lo + (hi - lo) / 2
    match nth(arr, mid) {
      Some(x) => if x < target
                 then search(arr, target, mid + 1, hi)
                 else search(arr, target, lo, mid),
      None => lo
    }
  }

export func lower_bound(arr: [int], target: int) -> Option[int] {
  let n = length(arr)
  let i = search(arr, target, 0, n)
  if i < n then Some(i) else None
}
```