```clever
fun lower_bound(arr: &Buf<I64>, target: I64): U64? {
  var lo = 0u64
  var hi = arr.len
  while (lo < hi) decreases (hi - lo) {
    val mid = lo + ((hi - lo) >> 1)
    if (arr[mid] < target) {
      lo = mid + 1u64
    } else {
      hi = mid
    }
  }
  if (lo < arr.len) { lo } else { null }
}
```