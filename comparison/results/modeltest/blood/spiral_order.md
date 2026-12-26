```blood
pub fn spiral_order(matrix: Vec<Vec<i64>>) -> Vec<i64> {
    let out: Vec<i64> = []
    if matrix.len() == 0 {
        return out
    }
    let width: u64 = matrix[0].len()
    for row in matrix {
        if row.len() < width {
            width = row.len()
        }
    }
    let top: u64 = 0
    let bottom: u64 = matrix.len()
    let left: u64 = 0
    let right: u64 = width
    while top < bottom && left < right {
        for c in left..right {
            out.push(matrix[top][c])
        }
        top += 1
        for r in top..bottom {
            out.push(matrix[r][right - 1])
        }
        right -= 1
        if top < bottom {
            let c: u64 = right
            while c > left {
                c -= 1
                out.push(matrix[bottom - 1][c])
            }
            bottom -= 1
        }
        if left < right {
            let r: u64 = bottom
            while r > top {
                r -= 1
                out.push(matrix[r][left])
            }
            left += 1
        }
    }
    out
}
```