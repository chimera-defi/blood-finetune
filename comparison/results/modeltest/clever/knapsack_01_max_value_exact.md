```clever
fun knapsack_01_max_value_exact(weights: &Buf<U64>, values: &Buf<U64>, capacity: U64): U64? {
  val n = if (weights.len < values.len) weights.len else values.len
  // Maps each reachable total weight (at most capacity) to its best total value.
  var best = Map<U64, U64>()
  best.set(0u64, 0u64)
  for (i in 0u64 until n) {
    val w = weights[i]
    val v = values[i]
    if (w <= capacity) {
      val room = capacity - w
      // Snapshot of the states before this item, so it is used at most once.
      val old = best.share()
      for ((k, x) in old) {
        if (k <= room) {
          val total = k + w
          val cand = x + v
          val cur = best.get(total) ?: cand
          best.set(total, if (cand > cur) cand else cur)
        }
      }
    }
  }
  best.get(capacity)
}
```