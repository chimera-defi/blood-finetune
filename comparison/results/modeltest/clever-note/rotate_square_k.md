```clever
fun rotate_square_k(matrix: &Buf<Buf<I64>>, k: I64): Buf<Buf<I64>> {
  var res = Buf<Buf<I64>>()
  val n = matrix.len
  for (i in 0u64 until n) {
    if (matrix[i].len != n) { return res }
  }
  val turns = ((k % 4i64) + 4i64) % 4i64
  for (i in 0u64 until n) {
    var row = Buf<I64>()
    for (j in 0u64 until n) {
      if (turns == 0i64) {
        row.push(matrix[i][j])
      } else if (turns == 1i64) {
        row.push(matrix[n - 1u64 - j][i])
      } else if (turns == 2i64) {
        row.push(matrix[n - 1u64 - i][n - 1u64 - j])
      } else {
        row.push(matrix[j][n - 1u64 - i])
      }
    }
    res.push(row)
  }
  res
}
```