```ailang
module sol

import std/option (Option, Some, None)
import std/string (chars, charCode)
import std/list (foldl)

type State = {ok: bool, cur: int, has: bool, total: int, rank: int}

pure func limit() -> int = 9223372036854775807

pure func unitRank(c: string) -> int =
  if c == "d" then 4
  else if c == "h" then 3
  else if c == "m" then 2
  else if c == "s" then 1
  else 0

pure func unitSize(c: string) -> int =
  if c == "d" then 86400
  else if c == "h" then 3600
  else if c == "m" then 60
  else 1

pure func fail(st: State) -> State = {st | ok: false}

pure func addDigit(st: State, d: int) -> State =
  if st.cur > (limit() - d) / 10 then fail(st)
  else {st | cur: st.cur * 10 + d, has: true}

pure func addUnit(st: State, c: string) -> State {
  let r = unitRank(c)
  let size = unitSize(c)
  if r == 0 || not st.has || r >= st.rank then fail(st)
  else if st.cur > (limit() - st.total) / size then fail(st)
  else {st | cur: 0, has: false, total: st.total + st.cur * size, rank: r}
}

pure func step(st: State, c: string) -> State {
  if not st.ok then st
  else {
    let code = charCode(c)
    if code >= 48 && code <= 57 then addDigit(st, code - 48)
    else addUnit(st, c)
  }
}

export func parse_duration(s: string) -> Option[int] {
  let start = {ok: true, cur: 0, has: false, total: 0, rank: 5}
  let end = foldl(step, start, chars(s))
  if end.ok && not end.has && end.rank < 5 then Some(end.total) else None
}
```