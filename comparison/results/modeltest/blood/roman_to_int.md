```blood
pub fn roman_to_int(s: str) -> i64 {
    let total: i64 = 0
    let prev: i64 = 0
    let i: u64 = s.len()
    while i > 0 {
        i = i - 1
        let value: i64 = match s.byte(i) {
            'I' => 1,
            'V' => 5,
            'X' => 10,
            'L' => 50,
            'C' => 100,
            'D' => 500,
            'M' => 1000,
            _ => 0,
        }
        if value == 0 {
            return 0
        }
        if value < prev {
            total = total - value
        } else {
            total = total + value
        }
        prev = value
    }
    total
}
```