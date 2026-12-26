```clever
fun codeUnits(s: &String): Buf<U32> {
  val bytes = s.utf8
  var out = Buf<U32>()
  var cur = 0u32
  for (i in 0u64 until bytes.len) {
    val c = bytes[i]
    if (i > 0u64 && (c & 0xC0u8) != 0x80u8) {
      out.push(cur)
      cur = 0u32
    }
    cur = (cur << 8u32) | c.toU32()
  }
  if (bytes.len > 0u64) {
    out.push(cur)
  }
  out
}

fun edit_distance(a: &String, b: &String): I64 {
  val x = codeUnits(a)
  val y = codeUnits(b)
  var row = Buf<I64>()
  var k = 0i64
  row.push(k)
  for (j in 0u64 until y.len) {
    k = k + 1i64
    row.push(k)
  }
  for (i in 0u64 until x.len) {
    var diag = row[0u64]
    row[0u64] = diag + 1i64
    for (j in 0u64 until y.len) {
      val up = row[j + 1u64]
      var best = if (x[i] == y[j]) { diag } else { diag + 1i64 }
      if (up + 1i64 < best) {
        best = up + 1i64
      }
      if (row[j] + 1i64 < best) {
        best = row[j] + 1i64
      }
      row[j + 1u64] = best
      diag = up
    }
  }
  row[y.len]
}
```