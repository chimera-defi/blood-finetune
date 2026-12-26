```blood
pub fn parse_duration(s: str) -> Option<i64> {
    let len: u64 = s.len()
    if len == 0 {
        return .None
    }
    let max: i64 = std.i64.MAX
    let total: i64 = 0
    let value: i64 = 0
    let has_digits: bool = false
    let last_scale: i64 = 86401
    for i in 0..len {
        let c: u8 = s.byte(i)
        if c >= '0' && c <= '9' {
            let digit: i64 = (c - '0').to_i64()
            if value > (max - digit) / 10 {
                return .None
            }
            value = value * 10 + digit
            has_digits = true
        } else {
            let scale: i64 = 0
            if c == 'd' {
                scale = 86400
            } else if c == 'h' {
                scale = 3600
            } else if c == 'm' {
                scale = 60
            } else if c == 's' {
                scale = 1
            } else {
                return .None
            }
            if !has_digits || scale >= last_scale {
                return .None
            }
            if value > (max - total) / scale {
                return .None
            }
            total += value * scale
            last_scale = scale
            value = 0
            has_digits = false
        }
    }
    if has_digits {
        return .None
    }
    .Some(total)
}
```