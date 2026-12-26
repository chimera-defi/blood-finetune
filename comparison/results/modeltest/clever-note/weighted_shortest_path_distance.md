```clever
fun heapPush(keys: &mut Buf<U64>, verts: &mut Buf<U64>, size: &mut U64, key: U64, vert: U64) {
  if (size == keys.len) {
    keys.push(key)
    verts.push(vert)
  }
  var i = size
  size = size + 1u64
  for (step in 0u64 until 64u64) {
    if (i > 0u64) {
      val p = (i - 1u64) / 2u64
      if (keys[p] > key) {
        val pk = keys[p]
        val pv = verts[p]
        keys[i] = pk
        verts[i] = pv
        i = p
      }
    }
  }
  keys[i] = key
  verts[i] = vert
}

fun heapDrop(keys: &mut Buf<U64>, verts: &mut Buf<U64>, size: &mut U64) {
  size = size - 1u64
  val key = keys[size]
  val vert = verts[size]
  var i = 0u64
  for (step in 0u64 until 64u64) {
    if (i < size / 2u64) {
      var c = i * 2u64 + 1u64
      if (c + 1u64 < size) {
        if (keys[c + 1u64] < keys[c]) { c = c + 1u64 }
      }
      if (keys[c] < key) {
        val ck = keys[c]
        val cv = verts[c]
        keys[i] = ck
        verts[i] = cv
        i = c
      }
    }
  }
  if (size > 0u64) {
    keys[i] = key
    verts[i] = vert
  }
}

fun weighted_shortest_path_distance(n: U64, adj: &Buf<Buf<U64>>, weights: &Buf<Buf<U64>>, source: U64, target: U64): U64? {
  if (source >= n || target >= n) { return null }
  if (source == target) { return Some(0u64) }

  val rows = if (adj.len < weights.len) adj.len else weights.len
  val limit = if (rows < n) rows else n

  var edges = 0u64
  for (u in 0u64 until limit) {
    edges = edges + (if (adj[u].len < weights[u].len) adj[u].len else weights[u].len)
  }

  var dist = Map<U64, U64>()
  var keys = Buf<U64>()
  var verts = Buf<U64>()
  var size = 0u64
  dist.set(source, 0u64)
  heapPush(keys, verts, size, 0u64, source)

  val maxCost = 0xFFFFFFFFFFFFFFFFu64

  for (round in 0u64 until edges + 1u64) {
    if (size > 0u64) {
      val d = keys[0u64]
      val u = verts[0u64]
      heapDrop(keys, verts, size)
      val best = dist.get(u) ?: 0u64
      if (d == best) {
        if (u == target) { return Some(d) }
        if (u < limit) {
          val count = if (adj[u].len < weights[u].len) adj[u].len else weights[u].len
          for (j in 0u64 until count) {
            val v = adj[u][j]
            val w = weights[u][j]
            if (v < n && w <= maxCost - d) {
              val nd = d + w
              var better = true
              val old = dist.get(v)
              if (old != null) { better = nd < old }
              if (better) {
                dist.set(v, nd)
                heapPush(keys, verts, size, nd, v)
              }
            }
          }
        }
      }
    }
  }
  dist.get(target)
}
```