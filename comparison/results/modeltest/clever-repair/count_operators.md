```clever
fun countOperatorBytes(bytes: &Bytes): U64 {
  var count = 0u64
  for (i in 0u64 until bytes.len) {
    val c = bytes[i]
    if (c == 43u8 || c == 45u8 || c == 42u8 || c == 47u8) {
      count = count + 1u64
    }
  }
  count
}

fun count_operators(expr: &String): U64 = countOperatorBytes(expr.utf8)
```