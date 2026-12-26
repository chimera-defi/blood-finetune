```clever
fun parse_duration(s: &String): I64? {
  val b = s.utf8
  val max = 9223372036854775807i64
  var total = 0i64
  var num = 0i64
  var hasDigits = false
  var lastRank = 5u8
  for (i in 0u64 until b.len) {
    val c = b[i]
    if (c >= 48u8 && c <= 57u8) {
      val d = (c - 48u8).toI64()
      if (num > (max - d) / 10i64) { return null }
      num = num * 10i64 + d
      hasDigits = true
    } else {
      var rank = 0u8
      var mult = 1i64
      if (c == 100u8) {
        rank = 4u8
        mult = 86400i64
      } else if (c == 104u8) {
        rank = 3u8
        mult = 3600i64
      } else if (c == 109u8) {
        rank = 2u8
        mult = 60i64
      } else if (c == 115u8) {
        rank = 1u8
      }
      if (rank == 0u8 || rank >= lastRank || !hasDigits) { return null }
      if (num > (max - total) / mult) { return null }
      total = total + num * mult
      lastRank = rank
      num = 0i64
      hasDigits = false
    }
  }
  if (hasDigits || lastRank == 5u8) { return null }
  total
}
```