```clever
fun top_k_frequent_values(values: &Buf<I64>, k: U64): Buf<I64> {
  var counts = Map<I64, U64>()
  for (i in 0u64 until values.len) {
    val x = values[i]
    val prev = counts.get(x) ?: 0u64
    counts.set(x, prev + 1u64)
  }

  // Rank key: higher count first, then ascending value (map iteration order).
  val n = values.len
  var ranked = Map<U64, I64>()
  var idx = 0u64
  for ((x, c) in counts) {
    ranked.set((n - c) * n + idx, x)
    idx = idx + 1u64
  }

  var result = Buf<I64>()
  for ((rank, x) in ranked) {
    if (result.len < k) {
      result.push(x)
    }
  }
  result
}
```