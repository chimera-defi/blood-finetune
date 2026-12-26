```blood
pub fn top_k_with_ties(values: Vec<i64>, k: u64) -> Vec<i64> {
    let out: Vec<i64> = []
    if k == 0 {
        return out
    }
    let sorted = values.clone()
    sorted.sort()
    let n = sorted.len()
    loop (i: u64 = 0) {
        if i >= n {
            break
        }
        let x: i64 = sorted[n - 1 - i]
        if i >= k && x != out[out.len() - 1] {
            break
        }
        out.push(x)
        continue(i + 1)
    }
    out
}
```