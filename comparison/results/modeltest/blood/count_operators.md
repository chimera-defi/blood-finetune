```blood
pub fn count_operators(expr: str) -> u64 {
    let count: u64 = 0
    for i in 0..expr.len() {
        let c = expr.byte(i)
        if c == '+' || c == '-' || c == '*' || c == '/' {
            count += 1
        }
    }
    count
}
```