```blood
pub fn first_overdraft_index(initial: i64, amounts: Vec<i64>) -> Option<u64> {
    let balance: i64 = initial
    for i in 0..amounts.len() {
        balance += amounts[i]
        if balance < 0 {
            return .Some(i)
        }
    }
    .None
}
```