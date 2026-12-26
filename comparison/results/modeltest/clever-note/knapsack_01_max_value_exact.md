```clever
fun knapsack_01_max_value_exact(weights: &Buf<U64>, values: &Buf<U64>, capacity: U64): U64? {
  val n = if (weights.len < values.len) { weights.len } else { values.len }
  // Maps each reachable total weight (<= capacity) to its best total value.
  var best = Map<U64, U64>()
  best.set(0u64, 0u64)
  for (i in 0u64 until n) {
    val w = weights[i]
    val v = values[i]
    if (w <= capacity) {
      val room = capacity - w
      val snap = best.share()
      for ((k, total) in snap) {
        if (k <= room) {
          val nk = k + w
          val cand = total + v
          val old = best.get(nk) ?: 0u64
          val top = if (old > cand) { old } else { cand }
          best.set(nk, top)
        }
      }
    }
  }
  best.get(capacity)
}
```