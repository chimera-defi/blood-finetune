```blood
pub fn search_rotated(arr: Vec<i64>, target: i64) -> Option<u64> {
    loop (lo: u64 = 0, hi: u64 = arr.len()) {
        if lo >= hi { break .None }
        let mid: u64 = lo + (hi - lo) / 2
        let v: i64 = arr[mid]
        if v == target { break .Some(mid) }
        if arr[lo] <= v {
            if arr[lo] <= target && target < v {
                continue(lo, mid)
            } else {
                continue(mid + 1, hi)
            }
        } else {
            if v < target && target <= arr[hi - 1] {
                continue(mid + 1, hi)
            } else {
                continue(lo, mid)
            }
        }
    }
}
```