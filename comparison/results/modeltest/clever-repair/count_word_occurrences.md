```clever
fun isSpaceByte(c: U8): Bool = c == 32u8 || (c >= 9u8 && c <= 13u8)

fun lowerByte(c: U8): U8 = if (c >= 65u8 && c <= 90u8) c + 32u8 else c

fun countInBytes(t: &Bytes, w: &Bytes): U64 {
  if (w.len == 0u64) { return 0u64 }
  var count = 0u64
  var length = 0u64
  var matching = true
  for (i in 0u64 until t.len + 1u64) {
    val c = if (i < t.len) t[i] else 32u8
    if (isSpaceByte(c)) {
      if (matching && length == w.len) {
        count = count + 1u64
      }
      length = 0u64
      matching = true
    } else {
      if (matching && length < w.len) {
        matching = lowerByte(c) == lowerByte(w[length])
      } else {
        matching = false
      }
      length = length + 1u64
    }
  }
  count
}

fun count_word_occurrences(text: &String, word: &String): U64 = countInBytes(text.utf8, word.utf8)
```