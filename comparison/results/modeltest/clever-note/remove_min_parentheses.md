```clever
fun remove_min_parentheses(s: &String): String {
  val src = s.utf8
  val n = src.len

  // Left to right: drop every ')' that has no unmatched '(' before it.
  var first = Bytes()
  var depth = 0u64
  for (i in 0u64 until n) {
    val c = src[i]
    if (c == 40u8) {
      depth = depth + 1u64
      first.push(c)
    } else if (c == 41u8) {
      if (depth > 0u64) {
        depth = depth - 1u64
        first.push(c)
      }
    } else {
      first.push(c)
    }
  }

  // Right to left: drop every '(' that has no unmatched ')' after it.
  val m = first.len
  var rev = Bytes()
  var closes = 0u64
  for (j in 0u64 until m) {
    val c = first[m - 1u64 - j]
    if (c == 41u8) {
      closes = closes + 1u64
      rev.push(c)
    } else if (c == 40u8) {
      if (closes > 0u64) {
        closes = closes - 1u64
        rev.push(c)
      }
    } else {
      rev.push(c)
    }
  }

  val k = rev.len
  var res = Bytes()
  for (j in 0u64 until k) {
    res.push(rev[k - 1u64 - j])
  }
  String.fromUtf8(res) ?: ""
}
```