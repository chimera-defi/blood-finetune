```clever
fun lowerByte(b: U8): U8 =
  if (b >= 65u8 && b <= 90u8) { b + 32u8 } else { b }

fun isSpaceByte(b: U8): Bool =
  b == 32u8 || (b >= 9u8 && b <= 13u8) || (b >= 28u8 && b <= 31u8)

fun count_word_occurrences(text: &String, word: &String): U64 {
  val t = text.utf8
  val w = word.utf8
  var count = 0u64
  var len = 0u64
  var same = true
  for (i in 0u64 until t.len) {
    val c = t[i]
    if (isSpaceByte(c)) {
      if (len > 0u64 && same && len == w.len) {
        count = count + 1u64
      }
      len = 0u64
      same = true
    } else {
      if (same) {
        if (len < w.len) {
          same = lowerByte(c) == lowerByte(w[len])
        } else {
          same = false
        }
      }
      len = len + 1u64
    }
  }
  if (len > 0u64 && same && len == w.len) {
    count = count + 1u64
  }
  count
}
```