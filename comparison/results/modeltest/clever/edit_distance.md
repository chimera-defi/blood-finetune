```clever
fun codepoints(s: &String): Buf<U32> {
  val raw = s.bytes()
  var out = Buf<U32>()
  var cur = 0u32
  var open = false
  for (i in 0u64 until raw.len) {
    val c = raw[i]
    if ((c & 192u8) == 128u8) {
      cur = (cur << 6u32) | (c & 63u8).toU32()
    } else {
      if (open) { out.push(cur) }
      cur = c.toU32()
      open = true
    }
  }
  if (open) { out.push(cur) }
  out
}

fun edit_distance(a: &String, b: &String): I64 {
  val x = codepoints(a)
  val y = codepoints(b)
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
      val del = up + 1i64
      val ins = row[j] + 1i64
      if (del < best) { best = del }
      if (ins < best) { best = ins }
      row[j + 1u64] = best
      diag = up
    }
  }
  row[y.len]
}
```