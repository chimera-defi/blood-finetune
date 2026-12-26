```clever
fun frequency_report_lines(text: &String): Buf<String> {
  val bytes = text.utf8
  var counts = Map<Bytes, U64>()
  var word = Bytes()
  for (i in 0u64 until bytes.len + 1u64) {
    val c = if (i < bytes.len) { bytes[i] } else { 32u8 }
    if (c == 32u8 || (c >= 9u8 && c <= 13u8)) {
      if (word.len > 0u64) {
        val prev = counts.get(word) ?: 0u64
        counts.set(word.share(), prev + 1u64)
        word = Bytes()
      }
    } else {
      if (c >= 65u8 && c <= 90u8) {
        word.push(c + 32u8)
      } else {
        word.push(c)
      }
    }
  }

  var ordered = Map<Bytes, String>()
  for ((k, v) in counts) {
    val inverted = 18446744073709551615u64 - v
    var key = Bytes()
    for (j in 0u64 until 8u64) {
      key.push((inverted >> (56u64 - j * 8u64)).truncU8())
    }
    key.append(k)
    val w = String.fromUtf8(k.share())!!
    ordered.set(key, "$w $v")
  }

  var lines = Buf<String>()
  for ((key, line) in ordered) {
    lines.push(line.share())
  }
  lines
}
```