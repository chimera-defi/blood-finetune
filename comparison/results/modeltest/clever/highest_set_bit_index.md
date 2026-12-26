```clever
fun highest_set_bit_index(n: U64): U64? {
  if (n == 0u64) { return null }
  var x = n
  var r = 0u64
  if (x >= 4294967296u64) {
    x = x >> 32
    r = r + 32u64
  }
  if (x >= 65536u64) {
    x = x >> 16
    r = r + 16u64
  }
  if (x >= 256u64) {
    x = x >> 8
    r = r + 8u64
  }
  if (x >= 16u64) {
    x = x >> 4
    r = r + 4u64
  }
  if (x >= 4u64) {
    x = x >> 2
    r = r + 2u64
  }
  if (x >= 2u64) {
    r = r + 1u64
  }
  Some(r)
}
```