```blood
pub fn longest_common_subsequence_length(a: str, b: str) -> u64 {
    let xs: Vec<u32> = []
    for c in a.chars() {
        xs.push(c)
    }
    let ys: Vec<u32> = []
    for c in b.chars() {
        ys.push(c)
    }
    let row: Vec<u64> = []
    for _ in 0..=ys.len() {
        row.push(0)
    }
    for i in 0..xs.len() {
        let diag: u64 = 0
        for j in 0..ys.len() {
            let up: u64 = row[j + 1]
            if xs[i] == ys[j] {
                row[j + 1] = diag + 1
            } else if row[j] > up {
                row[j + 1] = row[j]
            }
            diag = up
        }
    }
    row[ys.len()]
}
```