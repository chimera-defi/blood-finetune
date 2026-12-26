```clever
fun remove_min_parentheses(s: &String): String {
  val src = s.bytes()

  var first = Bytes()
  var open = 0u64
  for (i in 0u64 until src.len) {
    val c = src[i]
    if (c == 40u8) {
      open = open + 1u64
      first.push(c)
    } else if (c == 41u8) {
      if (open > 0u64) {
        open = open - 1u64
        first.push(c)
      }
    } else {
      first.push(c)
    }
  }

  var reversed = Bytes()
  var close = 0u64
  for (i in 0u64 until first.len) {
    val c = first[first.len - 1u64 - i]
    if (c == 41u8) {
      close = close + 1u64
      reversed.push(c)
    } else if (c == 40u8) {
      if (close > 0u64) {
        close = close - 1u64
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