```clever
fun first_overdraft_index(initial: I64, amounts: &Buf<I64>): U64? {
  var balance = initial.toI128()
  for (i in 0u64 until amounts.len) {
    balance = balance + amounts[i].toI128()
    if (balance < 0i128) { return i }
  }
  null
}
```