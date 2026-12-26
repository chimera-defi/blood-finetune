```blood
pub fn best_move(board: Vec<i64>, mark: i64) -> i64 {
    let lines: Vec<u64> = [0, 1, 2, 3, 4, 5, 6, 7, 8, 0, 3, 6, 1, 4, 7, 2, 5, 8, 0, 4, 8, 2, 4, 6]
    let passes: u64 = 2
    for pass in 0..passes {
        let target: i64 = if pass == 0 { mark } else { 3 - mark }
        for line in 0..lines.len() / 3 {
            let start: u64 = line * 3
            let owned: u64 = 0
            let gap: u64 = 9
            for at in start..start + 3 {
                let cell: u64 = lines[at]
                if board[cell] == target {
                    owned += 1
                } else if board[cell] == 0 {
                    gap = cell
                }
            }
            if owned == 2 && gap < 9 {
                return gap.to_i64()
            }
        }
    }
    for i in 0..board.len() {
        if board[i] == 0 {
            return i.to_i64()
        }
    }
    -1
}
```