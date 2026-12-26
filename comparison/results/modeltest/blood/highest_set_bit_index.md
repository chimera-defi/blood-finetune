```blood
pub fn highest_set_bit_index(n: u64) -> Option<u64> {
    if n == 0 {
        .None
    } else {
        loop (x: u64 = n, i: u64 = 0) {
            if x <= 1 {
                break .Some(i)
            }
            continue(x / 2, i + 1)
        }
    }
}
```