```ailang
module sol

import std/list (sortBy, filter, nth, length)
import std/option (Option, Some, None)

pure func cmpDesc(a: int, b: int) -> int =
  if a > b then -1 else if a < b then 1 else 0

export func top_k_with_ties(values: [int], k: int) -> [int] {
  if k == 0 then []
  else {
    let sorted = sortBy(cmpDesc, values)
    if k < 0 || k >= length(sorted) then sorted
    else match nth(sorted, k - 1) {
      Some(threshold) => filter(\x. x >= threshold, sorted),
      None => sorted
    }
  }
}
```