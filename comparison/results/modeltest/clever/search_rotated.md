```clever
fun search_rotated(arr: &Buf<I64>, target: I64): U64? {
  var lo = 0u64
  var hi = arr.len
  while (lo < hi) decreases (hi - lo) {
    val mid = lo + (hi - lo) / 2u64
    val v = arr[mid]
    if (v == target) { return mid }
    val first = arr[lo]
    if (first <= v) {
      if (first <= target && target < v) {
        hi = mid
      } else {
        lo = mid + 1u64
      }
    } else {
      val last = arr[hi - 1u64]
      if (v < target && target <= last) {
        lo = mid + 1u64
      } else {
        hi = mid
      }
    }
  }
  null
}
```