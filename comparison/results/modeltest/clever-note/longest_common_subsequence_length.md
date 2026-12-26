```clever
fun lcsChars(s: &Bytes): Buf<U32> {
  var out = Buf<U32>()
  var cur = 0u32
  for (i in 0u64 until s.len) {
    val x = s[i]
    if (i > 0u64 && (x & 192u8) != 128u8) {
      out.push(cur)
      cur = 0u32
    }
    cur = (cur << 8u32) | x.toU32()
  }
  if (s.len > 0u64) {
    out.push(cur)
  }
  out
}

fun longest_common_subsequence_length(a: &String, b: &String): U64 {
  val ab = a.utf8
  val bb = b.utf8
  val x = lcsChars(ab)
  val y = lcsChars(bb)
  var row = Buf<U64>()
  for (j in 0u64 until y.len +% 1u64) {
    row.push(0u64)
  }
  for (i in 0u64 until x.len) {
    var diag = 0u64
    for (j in 0u64 until y.len) {
      val up = row[j + 1u64]
      val left = row[j]
      var best = if (up > left) up else left
      if (x[i] == y[j]) {
        best = diag + 1u64
      }
      row[j + 1u64] = best
      diag = up
    }
  }
  row[y.len]
}
```