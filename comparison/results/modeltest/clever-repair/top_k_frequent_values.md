```clever
@derive(Eq, Ord)
data Rank(val inverted: U64, val value: I64)

fun top_k_frequent_values(values: &Buf<I64>, k: U64): Buf<I64> {
  var counts = Map<I64, U64>()
  for (i in 0u64 until values.len) {
    val v = values[i]
    val prev = counts.get(v) ?: 0u64
    counts.set(v, prev + 1u64)
  }

  // Ordered by inverted count first (higher frequency first), then by smaller value.
  var ranked = Map<Rank, I64>()
  for ((v, c) in counts) {
    val inverted = 18446744073709551615u64 - c
    ranked.set(Rank(inverted, v), v)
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