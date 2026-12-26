```ailang
module sol

import std/string (chars)
import std/list (any)

pure func digit(c: string) -> int =
  match c {
    "I" => 1,
    "V" => 5,
    "X" => 10,
    "L" => 50,
    "C" => 100,
    "D" => 500,
    "M" => 1000,
    _ => 0
  }

pure func total(cs: [string], acc: int) -> int =
  match cs {
    [] => acc,
    c :: rest => {
      let v = digit(c)
      match rest {
        [] => acc + v,
        d :: _ => if v < digit(d) then total(rest, acc - v) else total(rest, acc + v)
      }
    }
  }

export func roman_to_int(s: string) -> int {
  let cs = chars(s)
  if any(\c. digit(c) == 0, cs) then 0 else total(cs, 0)
}
```