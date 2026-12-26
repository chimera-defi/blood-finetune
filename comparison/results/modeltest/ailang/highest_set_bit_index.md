```ailang
module sol

import std/option (Option, Some, None)

pure func msb(n: int, acc: int) -> int =
  if n <= 1 then acc else msb(n >> 1, acc + 1)

export func highest_set_bit_index(n: int) -> Option[int] =
  if n == 0 then None
  else if n < 0 then Some(63)
  else Some(msb(n, 0))
```