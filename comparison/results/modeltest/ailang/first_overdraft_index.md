```ailang
module sol

import std/option (Option, Some, None)

pure func scan(balance: int, amounts: [int], index: int) -> Option[int] =
  match amounts {
    [] => None,
    amount :: rest => {
      let next = balance + amount
      if next < 0 then Some(index) else scan(next, rest, index + 1)
    }
  }

export func first_overdraft_index(initial: int, amounts: [int]) -> Option[int] =
  scan(initial, amounts, 0)
```