```vera
public fn first_overdraft_index(@Int, @Array<Int> -> @Option<Nat>)
  requires(true)
  ensures(true)
  effects(pure)
{
  scan_ledger(@Int.0, @Array<Int>.0, 0)
}
where {
  fn scan_ledger(@Int, @Array<Int>, @Nat -> @Option<Nat>)
    requires(@Nat.0 <= array_length(@Array<Int>.0))
    ensures(true)
    decreases(array_length(@Array<Int>.0) - @Nat.0)
    effects(pure)
  {
    if @Nat.0 >= array_length(@Array<Int>.0) then {
      None
    } else {
      let @Int = @Array<Int>.0[@Nat.0];
      if @Int.1 < 0 && @Int.0 < 0 then {
        Some(@Nat.0)
      } else {
        let @Int = @Int.1 + @Int.0;
        if @Int.0 < 0 then {
          Some(@Nat.0)
        } else {
          scan_ledger(@Int.0, @Array<Int>.0, @Nat.0 + 1)
        }
      }
    }
  }
}
```