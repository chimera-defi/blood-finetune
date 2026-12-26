```clever
fun weighted_shortest_path_distance(n: U64, adj: &Buf<Buf<U64>>, weights: &Buf<Buf<U64>>, source: U64, target: U64): U64? {
  if (source >= n || target >= n) { return null }
  if (source == target) { return 0u64 }

  val rows = if (adj.len < weights.len) adj.len else weights.len
  val lim = if (rows < n) rows else n

  // Upper bound on the number of heap pushes
  var total = 1u64
  for (u in 0u64 until lim) {
    val a = adj[u].len
    val b = weights[u].len
    total = total + (if (a < b) a else b)
  }

  var dist = Map<U64, U64>()
  dist.set(source, 0u64)

  // Binary min-heap of (distance, vertex), with an explicit size
  var hd = Buf<U64>()
  var hv = Buf<U64>()
  hd.push(0u64)
  hv.push(source)
  var size = 1u64

  for (step in 0u64 until total) {
    if (size > 0u64) {
      val d = hd[0u64]
      val u = hv[0u64]
      if (u == target) { return d }

      // Remove the root: sift the last entry down
      size = size - 1u64
      val lastD = hd[size]
      val lastV = hv[size]
      var i = 0u64
      var moving = true
      for (level in 0u64 until 64u64) {
        if (moving) {
          var c = i * 2u64 + 1u64
          if (c < size) {
            if (c + 1u64 < size) {
              if (hd[c + 1u64] < hd[c]) { c = c + 1u64 }
            }
            if (hd[c] < lastD) {
              val cd = hd[c]
              val cv = hv[c]
              hd[i] = cd
              hv[i] = cv
              i = c
            } else {
              moving = false
            }
          } else {
            moving = false
          }
        }
      }
      hd[i] = lastD
      hv[i] = lastV

      val best = dist.get(u) ?: 0u64
      if (d == best && u < lim) {
        val a = adj[u].len
        val b = weights[u].len
        val count = if (a < b) a else b
        for (e in 0u64 until count) {
          val v = adj[u][e]
          val w = weights[u][e]
          // Paths whose cost does not fit in U64 are skipped
          if (v < n && w <= 18446744073709551615u64 - d) {
            val nd = d + w
            var better = true
            val old = dist.get(v)
            if (old != null) { better = nd < old }
            if (better) {
              dist.set(v, nd)
              if (size == hd.len) {
                hd.push(nd)
                hv.push(v)
              }
              var j = size
              size = size + 1u64
              var rising = true
              for (level in 0u64 until 64u64) {
                if (rising && j > 0u64) {
                  val p = (j - 1u64) / 2u64
                  if (nd < hd[p]) {
                    val pd = hd[p]
                    val pv = hv[p]
                    hd[j] = pd
                    hv[j] = pv
                    j = p
                  } else {
                    rising = false
                  }
                }
              }
              hd[j] = nd
              hv[j] = v
            }
          }
        }
      }
    }
  }
  null
}
```