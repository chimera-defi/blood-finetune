```clever
fun spiral_order(matrix: &Buf<Buf<I64>>): Buf<I64> {
  var res = Buf<I64>()
  val rows = matrix.len
  if (rows == 0u64) { return res }

  var cols = matrix[0u64].len
  for (i in 1u64 until rows) {
    if (matrix[i].len < cols) { cols = matrix[i].len }
  }

  val shorter = if (rows < cols) { rows } else { cols }
  val layers = (shorter + 1u64) / 2u64

  for (k in 0u64 until layers) {
    val top = k
    val bottom = rows - 1u64 - k
    val left = k
    val right = cols - 1u64 - k

    for (c in left until right + 1u64) {
      res.push(matrix[top][c])
    }
    for (r in top + 1u64 until bottom + 1u64) {
      res.push(matrix[r][right])
    }
    if (bottom > top && right > left) {
      for (i in 0u64 until right - left) {
        res.push(matrix[bottom][right - 1u64 - i])
      }
      for (i in 0u64 until bottom - top - 1u64) {
        res.push(matrix[bottom - 1u64 - i][left])
      }
    }
  }
  res
}
```