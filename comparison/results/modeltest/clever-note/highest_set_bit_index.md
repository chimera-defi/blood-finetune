```clever
fun highest_set_bit_index(n: U64): U64? {
  if (n == 0u64) { return null }
  var x = n
  var index = 0u64
  for (i in 0u64 until 63u64) {
    if (x > 1u64) {
      x = x >> 1
      index = index + 1u64
    }
  }
  Some(index)
}
```