```clever
fun completing_cell(board: &Buf<I64>, mark: I64): I64 {
  for (k in 0u64 until 8u64) {
    var pos = 0u64
    var step = 1u64
    var cell = 0i64
    var cellStep = 1i64
    if (k == 1u64) {
      pos = 3u64
      cell = 3i64
    } else if (k == 2u64) {
      pos = 6u64
      cell = 6i64
    } else if (k == 3u64) {
      step = 3u64
      cellStep = 3i64
    } else if (k == 4u64) {
      pos = 1u64
      cell = 1i64
      step = 3u64
      cellStep = 3i64
    } else if (k == 5u64) {
      pos = 2u64
      cell = 2i64
      step = 3u64
      cellStep = 3i64
    } else if (k == 6u64) {
      step = 4u64
      cellStep = 4i64
    } else if (k == 7u64) {
      pos = 2u64
      cell = 2i64
      step = 2u64
      cellStep = 2i64
    }
    var marks = 0u64
    var empties = 0u64
    var spot = -1i64
    for (j in 0u64 until 3u64) {
      val v = board[pos]
      if (v == mark) {
        marks = marks + 1u64
      } else if (v == 0i64) {
        empties = empties + 1u64
        spot = cell
      }
      pos = pos + step
      cell = cell + cellStep
    }
    if (marks == 2u64 && empties == 1u64) { return spot }
  }
  -1i64
}

fun best_move(board: &Buf<I64>, mark: I64): I64 {
  val win = completing_cell(board, mark)
  if (win >= 0i64) { return win }
  val block = completing_cell(board, 3i64 - mark)
  if (block >= 0i64) { return block }
  var cell = 0i64
  for (i in 0u64 until board.len) {
    if (board[i] == 0i64) { return cell }
    cell = cell + 1i64
  }
  -1i64
}
```