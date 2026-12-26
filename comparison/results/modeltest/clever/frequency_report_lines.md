```clever
fun frequency_report_lines(text: &String): Buf<String> {
  val data = text.bytes()
  var counts = Map<Bytes, U64>()
  var word = Bytes()
  for (i in 0u64 until data.len + 1u64) {
    var c = 32u8
    if (i < data.len) { c = data[i] }
    if (c == 32u8 || (c >= 9u8 && c <= 13u8)) {
      if (word.len > 0u64) {
        val seen = counts.get(word) ?: 0u64
        counts.set(word.share(), seen + 1u64)
        word.clear()
      }
    } else {
      if (c >= 65u8 && c <= 90u8) {
        word.push(c + 32u8)
      } else {
        word.push(c)
      }
    }
  }

  // Key: big-endian inverted count, then the word, so ascending order is the report order.
  var ordered = Map<Bytes, String>()
  for ((w, n) in counts) {
    var key = Bytes()
    val inverted = 18446744073709551615u64 - n
    for (j in 0u64 until 8u64) {
      key.push((inverted >> (56u64 - 8u64 * j)).truncU8())
    }
    key.append(w)
    val name = String.fromUtf8(w.share())!!
    ordered.set(key, "$name $n")
  }

  var lines = Buf<String>()
  for ((key, line) in ordered) {
    lines.push(line.share())
  }
  lines
}
```