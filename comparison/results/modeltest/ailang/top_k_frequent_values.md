```ailang
module sol

import std/list (foldl, map, sortBy, take)
import std/map as M
import std/option (Option, Some, None)

pure func addValue(m: M.Map[int, int], v: int) -> M.Map[int, int] =
  match M.lookup(m, v) {
    Some(c) => M.insert(m, v, c + 1),
    None => M.insert(m, v, 1)
  }

pure func unsignedKey(x: int) -> int =
  x ^ 0x8000000000000000

pure func compareEntries(a: (int, int), b: (int, int)) -> int {
  let (va, ca) = a
  let (vb, cb) = b
  if ca > cb then 0 - 1
  else if ca < cb then 1
  else if unsignedKey(va) < unsignedKey(vb) then 0 - 1
  else if unsignedKey(va) > unsignedKey(vb) then 1
  else 0
}

pure func firstOfPair(p: (int, int)) -> int {
  let (v, _) = p
  v
}

export func top_k_frequent_values(values: [int], k: int) -> [int] {
  let counts = foldl(addValue, M.empty(), values)
  let ordered = map(firstOfPair, sortBy(compareEntries, M.toList(counts)))
  if k < 0 then ordered else take(k, ordered)
}
```