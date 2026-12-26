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

  var res = Buf<I64>()
  var i = keys.len
  while (i > 0u64 && res.len < k) decreases (i) {
    i = i - 1u64
    val key = keys[i]
    val c = counts.get(key) ?: 0u64
    for (j in 0u64 until c) {
      res.push(key)
    }
  }
  res
}
```