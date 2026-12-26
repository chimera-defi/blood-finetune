```clever
fun codepoints(raw: &Bytes): Buf<U32> {
  var out = Buf<U32>()
  var cur = 0u32
  var started = false
  for (i in 0u64 until raw.len) {
    val c = raw[i]
    if ((c & 192u8) == 128u8) {
      cur = (cur << 6u32) | (c & 63u8).toU32()
    } else {
      if (started) { out.push(cur) }
      cur = c.toU32()
      started = true
    }
  }
  if (started) { out.push(cur) }
  out
}

fun edit_distance(a: &String, b: &String): I64 {
  val x = codepoints(a.utf8)
  val y = codepoints(b.utf8)
  var row = Buf<I64>()
  var start = 0i64
  row.push(start)
  for (j in 0u64 until y.len) {
    start = start + 1i64
    row.push(start)
  }
  var total = 0i64
  for (i in 0u64 until x.len) {
    var diag = total
    total = total + 1i64
    row[0u64] = total
    for (j in 0u64 until y.len) {
      val up = row[j + 1u64]
      var best = if (x[i] == y[j]) diag else diag + 1i64
      val above = up + 1i64
      val left = row[j] + 1i64
      if (above < best) { best = above }
      if (left < best) { best = left }
      row[j + 1u64] = best
      diag = up
    }
  }
  row[y.len]
}
```