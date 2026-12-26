```clever
fun top_k_with_ties(values: &Buf<I64>, k: U64): Buf<I64> {
  var counts = Map<I64, U64>()
  for (i in 0u64 until values.len) {
    val x = values[i]
    val prev = counts.get(x) ?: 0u64
    counts.set(x, prev + 1u64)
  }

  var keys = Buf<I64>()
  for ((key, count) in counts) {
    keys.push(key)
  }

  var result = Buf<I64>()
  var pos = keys.len
  while (pos > 0u64 && result.len < k) decreases (pos) {
    pos = pos - 1u64
    val value = keys[pos]
    val times = counts.get(value) ?: 0u64
    for (j in 0u64 until times) {
      result.push(value)
    }
  }
  result
}
```