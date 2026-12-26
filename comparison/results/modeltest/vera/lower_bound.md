```vera
public fn lower_bound(@Array<Int>, @Int -> @Option<Nat>)
  requires(true)
  ensures(true)
  effects(pure)
{
  search_range(@Array<Int>.0, @Int.0, 0, array_length(@Array<Int>.0))
}
where {
  fn search_range(@Array<Int>, @Int, @Nat, @Nat -> @Option<Nat>)
    requires(@Nat.1 <= @Nat.0)
    requires(@Nat.0 <= array_length(@Array<Int>.0))
    ensures(true)
    decreases(@Nat.0 - @Nat.1)
    effects(pure)
  {
    if @Nat.1 < @Nat.0 then {
      let @Nat = @Nat.1 + (@Nat.0 - @Nat.1) / 2;
      if @Array<Int>.0[@Nat.0] < @Int.0 then {
        search_range(@Array<Int>.0, @Int.0, @Nat.0 + 1, @Nat.1)
      } else {
        search_range(@Array<Int>.0, @Int.0, @Nat.2, @Nat.0)
      }
    } else {
      if @Nat.1 < array_length(@Array<Int>.0) then {
        Some(@Nat.1)
      } else {
        None
      }
    }
  }
}
```