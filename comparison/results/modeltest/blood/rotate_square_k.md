```blood
pub fn rotate_square_k(matrix: Vec<Vec<i64>>, k: i64) -> Vec<Vec<i64>> {
    let n: u64 = matrix.len()
    for row in matrix {
        if row.len() != n {
            return []
        }
    }
    let turns: i64 = ((k % 4) + 4) % 4
    let out: Vec<Vec<i64>> = []
    for i in 0..n {
        let line: Vec<i64> = []
        for j in 0..n {
            let value: i64 = if turns == 1 {
                matrix[n - 1 - j][i]
            } else if turns == 2 {
                matrix[n - 1 - i][n - 1 - j]
            } else if turns == 3 {
                matrix[j][n - 1 - i]
            } else {
                matrix[i][j]
            }
            line.push(value)
        }
        out.push(move line)
    }
    out
}
```