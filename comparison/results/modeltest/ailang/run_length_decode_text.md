```ailang
module sol

import std/option (Option, Some, None)
import std/list (foldl, reverse)
import std/string (chars, charCode, repeat, join)

type State = { bad: bool, ch: string, count: int, total: int, parts: [string] }

pure func isDigitChar(c: string) -> bool =
  charCode(c) >= 48 && charCode(c) <= 57

pure func addDigit(s: State, c: string) -> State {
  let d = charCode(c) - 48
  let n = s.count * 10 + d
  if s.count == 0 && d == 0 then {s | bad: true}
  else if s.total + n > 1000000 then {s | bad: true}
  else {s | count: n}
}

pure func step(s: State, c: string) -> State =
  if s.bad then s
  else if s.ch == "" then {s | ch: c}
  else if isDigitChar(c) then addDigit(s, c)
  else if s.count == 0 then {s | bad: true}
  else {s | ch: c, count: 0, total: s.total + s.count, parts: repeat(s.ch, s.count) :: s.parts}

pure func finish(s: State) -> Option[string] =
  if s.bad then None
  else if s.ch == "" then Some("")
  else if s.count == 0 then None
  else Some(join("", reverse(repeat(s.ch, s.count) :: s.parts)))

export func run_length_decode_text(encoded: string) -> Option[string] {
  let start: State = { bad: false, ch: "", count: 0, total: 0, parts: [] }
  finish(foldl(\s c. step(s, c), start, chars(encoded)))
}
```