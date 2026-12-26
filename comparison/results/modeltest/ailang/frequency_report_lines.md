```ailang
module sol

import std/string (words, toLower, length)
import std/list (map, filter, foldl, sortBy)
import std/map as M
import std/option (Option, Some, None)

pure func bump(m: M.Map[string, int], w: string) -> M.Map[string, int] =
  match M.lookup(m, w) {
    Some(n) => M.insert(m, w, n + 1),
    None => M.insert(m, w, 1)
  }

pure func order(a: (string, int), b: (string, int)) -> int {
  let (wa, na) = a
  let (wb, nb) = b
  if na != nb then nb - na
  else if wa < wb then 0 - 1
  else if wa > wb then 1
  else 0
}

pure func render(p: (string, int)) -> string {
  let (w, n) = p
  "${w} ${show(n)}"
}

export func frequency_report_lines(text: string) -> [string] {
  let tokens = filter(\w. length(w) > 0, words(text))
  let lowered = map(\w. toLower(w), tokens)
  let counts = foldl(\m w. bump(m, w), M.empty(), lowered)
  map(render, sortBy(order, M.toList(counts)))
}
```