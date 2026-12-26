```ailang
module sol

import std/list (nth, length)
import std/option (Option, Some, None)

func go(arr: [int], target: int, lo: int, hi: int) -> Option[int] =
  if lo > hi then None
  else {
    let mid = lo + (hi - lo) / 2
    match nth(arr, mid) {
      None => None,
      Some(m) =>
        if m == target then Some(mid)
        else match nth(arr, lo) {
          None => None,
          Some(l) =>
            match nth(arr, hi) {
              None => None,
              Some(h) =>
                if l <= m then {
                  if l <= target && target < m
                  then go(arr, target, lo, mid - 1)
                  else go(arr, target, mid + 1, hi)
                } else {
                  if m < target && target <= h
                  then go(arr, target, mid + 1, hi)
                  else go(arr, target, lo, mid - 1)
                }
            }
        }
    }
  }

export func search_rotated(arr: [int], target: int) -> Option[int] =
  go(arr, target, 0, length(arr) - 1)
```