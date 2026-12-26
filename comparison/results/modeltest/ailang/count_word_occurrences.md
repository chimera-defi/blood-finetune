```ailang
module sol

import std/string (words, toLower)
import std/list (filter, length)

export func count_word_occurrences(text: string, word: string) -> int {
  let target = toLower(word)
  if target == "" then 0
  else length(filter(\w. toLower(w) == target, words(text)))
}
```