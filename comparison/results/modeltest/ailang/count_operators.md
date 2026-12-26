```ailang
module sol

import std/string (chars)
import std/list (filter, length)

export func count_operators(expr: string) -> int =
  length(filter(\c. c == "+" || c == "-" || c == "*" || c == "/", chars(expr)))
```