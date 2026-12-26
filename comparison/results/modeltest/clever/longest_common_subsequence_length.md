```clever
fun decodeChars(bytes: &Bytes, out: &mut Buf<U64>) {
  var cur = 0u64
  var started = false
  for (i in 0u64 until bytes.len) {
    val c = bytes[i]
    if ((c & 0xC0u8) == 0x80u8) {
      cur = cur *% 256u64 +% c.toU64()
    } else {
      if (started) { out.push(cur) }
      cur = c.toU64()
      started = true
    }
  }
  if (started) { out.push(cur) }
}

fun longest_common_subsequence_length(a: &String, b: &String): U64 {
  val aBytes = a.bytes()
  val bBytes = b.bytes()
  var xs = Buf<U64>()
  var ys = Buf<U64>()
  decodeChars(aBytes, xs)
  decodeChars(bBytes, ys)

  var row = Buf<U64>()
  for (j in 0u64 until ys.len + 1u64) {
    row.push(0u64)
  }

  for (i in 0u64 until xs.len) {
    var diag = 0u64
    for (j in 0u64 until ys.len) {
      val up = row[j + 1u64]
      val left = row[j]
      var best = if (up > left) { up } else { left }
      if (xs[i] == ys[j]) {
        best = diag + 1u64
      }
      row[j + 1u64] = best
      diag = up
    }
  }
  row[ys.len]
}
```