```blood
pub fn edit_distance(a: str, b: str) -> i64 {
    let target: Vec<u32> = []
    let row: Vec<i64> = []
    let width: i64 = 0
    row.push(0)
    for c in b.chars() {
        target.push(c)
        width += 1
        row.push(width)
    }
    let i: i64 = 0
    for c in a.chars() {
        i += 1
        let diag: i64 = row[0]
        row[0] = i
        for j in 0..target.len() {
            let up: i64 = row[j + 1]
            let left: i64 = row[j]
            let cost: i64 = if c == target[j] { 0 } else { 1 }
            let best: i64 = std.num.min(std.num.min(up + 1, left + 1), diag + cost)
            row[j + 1] = best
            diag = up
        }
    }
    row[target.len()]
}
```