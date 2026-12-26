```blood
pub fn run_length_decode_text(encoded: str) -> Option<str> {
    let out: str = ""
    let total: u64 = 0
    let i: u64 = 0
    let n: u64 = encoded.len()
    let limit: u64 = 1000000
    while i < n {
        let lead: u8 = encoded.byte(i)
        let width: u64 = if lead < 128 {
            1
        } else if lead < 224 {
            2
        } else if lead < 240 {
            3
        } else {
            4
        }
        let start: u64 = i
        i += width
        if i >= n {
            return .None
        }
        let first: u8 = encoded.byte(i)
        if first < '1' || first > '9' {
            return .None
        }
        let count: u64 = 0
        while i < n {
            let b: u8 = encoded.byte(i)
            if b < '0' || b > '9' {
                break
            }
            count = count * 10 + (b - '0').to_u64()
            if count > limit {
                return .None
            }
            i += 1
        }
        if count > limit - total {
            return .None
        }
        total += count
        let ch: view str = encoded[start..start + width]
        for _ in 0..count {
            out.push(ch)
        }
    }
    .Some(out)
}
```