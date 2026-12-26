```clever
fun completing(board: &Buf<I64>, m: I64): U64? {
  val lines = [
    0u64, 1u64, 2u64,
    3u64, 4u64, 5u64,
    6u64, 7u64, 8u64,
    0u64, 3u64, 6u64,
    1u64, 4u64, 7u64,
    2u64, 5u64, 8u64,
    0u64, 4u64, 8u64,
    2u64, 4u64, 6u64
  ]
  for (l in 0u64 until 8u64) {
    var mine = 0u64
    var empties = 0u64
    var gap = 0u64
    for (k in 0u64 until 3u64) {
      val cell = lines[l * 3u64 + k]
      if (board[cell] == m) { mine = mine + 1u64 }
      if (board[cell] == 0i64) {
        empties = empties + 1u64
        gap = cell
      }
    }
    if (mine == 2u64 && empties == 1u64) { return gap }
  }
  null
}

fun toIndex(cell: U64): I64 {
  var r = 0i64
  for (i in 0u64 until cell) { r = r + 1i64 }
  r
}

fun best_move(board: &Buf<I64>, mark: I64): I64 {
  val win = completing(board, mark)
  if (win != null) { return toIndex(win) }
  val block = completing(board, 3i64 - mark)
  if (block != null) { return toIndex(block) }
  for (i in 0u64 until 9u64) {
    if (board[i] == 0i64) { return toIndex(i) }
  }
  -1i64
}
```