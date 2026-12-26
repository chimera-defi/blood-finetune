```clever
fun roman_to_int(s: &String): I64 {
  var total = 0i64
  var prev = 0i64
  for (i in 0u64 until s.len) {
    val c = s.share()[i]
    val v = when (c) {
      73u8 -> 1i64
      86u8 -> 5i64
      88u8 -> 10i64
      76u8 -> 50i64
      67u8 -> 100i64
      68u8 -> 500i64
      77u8 -> 1000i64
      else -> 0i64
    }
    if (v == 0i64) { return 0i64 }
    total = total + v
    if (prev < v) { total = total - prev - prev }
    prev = v
  }
  total
}
```