```blood
pub fn remove_min_parentheses(s: str) -> str {
    let n: u64 = s.len()
    let dead: Vec<bool> = []
    let stack: Vec<u64> = []
    for i in 0..n {
        dead.push(false)
        let c: u8 = s.byte(i)
        if c == '(' {
            stack.push(i)
        } else if c == ')' {
            if stack.is_empty() {
                dead[i] = true
            } else {
                let _ = stack.pop() ?? 0
            }
        }
    }
    for j in stack {
        dead[j] = true
    }
    let out: str = ""
    let start: u64 = 0
    for k in 0..n {
        if dead[k] {
            out.push(s[start..k])
            start = k + 1
        }
    }
    out.push(s[start..n])
    out
}
```