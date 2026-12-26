```blood
pub fn top_k_frequent_values(values: Vec<i64>, k: u64) -> Vec<i64> {
    let counts: Map<i64, u64> = Map.new()
    let distinct: Vec<i64> = []
    for v in values {
        let seen = counts.lookup(v) ?? 0
        if seen == 0 {
            distinct.push(v)
        }
        counts.insert(v, seen + 1)
    }
    distinct.sort_by { (a: i64, b: i64) -> Ordering =>
        let count_a = counts.lookup(a) ?? 0
        let count_b = counts.lookup(b) ?? 0
        if count_a == count_b { a.cmp(b) } else { count_b.cmp(count_a) }
    }
    let n = std.num.min(k, distinct.len())
    distinct.slice(0, n)
}
```