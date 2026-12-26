```ailang
module sol

import std/list (foldl)
import std/string (chars, join)

pure func dropClose(st: (int, [string]), c: string) -> (int, [string]) {
  let (depth, acc) = st
  if c == "(" then (depth + 1, c :: acc)
  else if c == ")" then {
    if depth > 0 then (depth - 1, c :: acc) else (depth, acc)
  } else (depth, c :: acc)
}

pure func dropOpen(st: (int, [string]), c: string) -> (int, [string]) {
  let (depth, acc) = st
  if c == ")" then (depth + 1, c :: acc)
  else if c == "(" then {
    if depth > 0 then (depth - 1, c :: acc) else (depth, acc)
  } else (depth, c :: acc)
}

export func remove_min_parentheses(s: string) -> string {
  let (_, reversed) = foldl(dropClose, (0, []), chars(s))
  let (_, result) = foldl(dropOpen, (0, []), reversed)
  join("", result)
}
```