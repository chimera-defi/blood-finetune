```clever
fun top_k_frequent_values(values: &Buf<I64>, k: U64): Buf<I64> {
  var counts = Map<I64, U64>()
  for (i in 0u64 until values.len) {
    val v = values[i]
    val prev = counts.get(v) ?: 0u64
    counts.set(v, prev + 1u64)
  }

  // Key: inverted count in the high half, ascending-value position in the low half.
  var ranked = Map<U128, I64>()
  var position = 0u64
  for ((v, c) in counts) {
    val inverted = 18446744073709551615u64 - c
    val key = inverted.toU128() * 18446744073709551616u128 + position.toU128()
    ranked.set(key, v)
    position = position + 1u64
  }

  var result = Buf<I64>()
  for ((key, v) in ranked) {
    if (result.len < k) {
      result.push(v)
    }
  }
  result
}
```