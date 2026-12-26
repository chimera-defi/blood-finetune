```clever
fun spiral_order(matrix: &Buf<Buf<I64>>): Buf<I64> {
  var result = Buf<I64>()
  val height = matrix.len
  if (height == 0u64) { return result }

  var width = matrix[0u64].len
  for (i in 1u64 until height) {
    if (matrix[i].len < width) { width = matrix[i].len }
  }
  if (width == 0u64) { return result }

  val shorter = if (height < width) { height } else { width }
  val layers = shorter / 2u64 + shorter % 2u64

  for (k in 0u64 until layers) {
    val top = k
    val bottom = height - k
    val left = k
    val right = width - k

    for (j in left until right) {
      result.push(matrix[top][j])
    }
    for (i in top + 1u64 until bottom) {
      result.push(matrix[i][right - 1u64])
    }
    if (bottom - top > 1u64 && right - left > 1u64) {
      for (d in 1u64 until right - left) {
        result.push(matrix[bottom - 1u64][right - 1u64 - d])
      }
      for (d in 1u64 until bottom - top - 1u64) {
        result.push(matrix[bottom - 1u64 - d][left])
      }
    }
  }
  result
}
```