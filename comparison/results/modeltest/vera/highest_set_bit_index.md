```vera
public fn highest_set_bit_index(@Nat -> @Option<Nat>)
  requires(true)
  ensures(true)
  effects(pure)
{
  if @Nat.0 == 0 then {
    None
  } else {
    Some(floor_log_two(@Nat.0))
  }
}

private fn floor_log_two(@Nat -> @Nat)
  requires(@Nat.0 > 0)
  ensures(@Nat.result < @Nat.0)
  decreases(@Nat.0)
  effects(pure)
{
  if @Nat.0 <= 1 then {
    0
  } else {
    1 + floor_log_two(@Nat.0 / 2)
  }
}
```