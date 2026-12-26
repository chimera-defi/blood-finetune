```blood
pub fn lower_bound(arr: Vec<i64>, target: i64) -> Option<u64> {
    let lo: u64 = 0
    let hi: u64 = arr.len()
    while lo < hi {
        let mid: u64 = lo + (hi - lo) / 2
        if arr[mid] < target {
            lo = mid + 1
        } else {
            hi = mid
        }
    }
    if lo < arr.len() { .Some(lo) } else { .None }
}
```