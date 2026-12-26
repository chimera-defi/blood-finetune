```clever
fun remove_min_parentheses(s: &String): String {
  val src = s.utf8.share()

  var kept = Bytes()
  var opens = 0u64
  for (i in 0u64 until src.len) {
    val c = src[i]
    if (c == 40u8) {
      opens = opens + 1u64
      kept.push(c)
    } else if (c == 41u8) {
      if (opens > 0u64) {
        opens = opens - 1u64
        kept.push(c)
      }
    } else {
      kept.push(c)
    }
  }

  var reversed = Bytes()
  var closes = 0u64
  for (i in 0u64 until kept.len) {
    val c = kept[kept.len - 1u64 - i]
    if (c == 41u8) {
      closes = closes + 1u64
      reversed.push(c)
    } else if (c == 40u8) {
      if (closes > 0u64) {
        closes = closes - 1u64
        reversed.push(c)
      }
    } else {
      reversed.push(c)
    }
  }

  var out = Bytes()
  for (i in 0u64 until reversed.len) {
    out.push(reversed[reversed.len - 1u64 - i])
  }

  String.fromUtf8(out)!!
}
```