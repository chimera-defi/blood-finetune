```blood
pub fn knapsack_01_max_value_exact(weights: Vec<u64>, values: Vec<u64>, capacity: u64) -> Option<u64> {
    let n: u64 = std.num.min(weights.len(), values.len())

    // Saturate at capacity: if all items together are too light, no table is needed.
    let reach: u64 = 0
    for i in 0..n {
        if weights[i] >= capacity - reach {
            reach = capacity
        } else {
            reach += weights[i]
        }
    }
    if reach < capacity {
        return .None
    }

    let best: Vec<Option<u64>> = [.Some(0)]
    for _c in 0..capacity {
        best.push(.None)
    }

    for i in 0..n {
        let w: u64 = weights[i]
        let v: u64 = values[i]
        if w <= capacity {
            loop (c: u64 = capacity) {
                if best[c - w] is .Some(prev) {
                    let candidate: u64 = prev + v
                    let better: bool = match best[c] {
                        .Some(current) => candidate > current,
                        .None => true,
                    }
                    if better {
                        best[c] = .Some(candidate)
                    }
                }
                if c == w {
                    break
                }
                continue(c - 1)
            }
        }
    }

    best[capacity]
}
```