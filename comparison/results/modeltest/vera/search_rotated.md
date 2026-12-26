```vera
public fn search_rotated(@Array<Int>, @Int -> @Option<Nat>)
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
    if @Nat.1 >= @Nat.0 then {
      None
    } else {
      let @Nat = @Nat.1 + (@Nat.0 - @Nat.1) / 2;
      let @Int = @Array<Int>.0[@Nat.0];
      if @Int.0 == @Int.1 then {
        Some(@Nat.0)
      } else {
        let @Int = @Array<Int>.0[@Nat.2];
        if @Int.0 <= @Int.1 then {
          if @Int.0 <= @Int.2 && @Int.2 < @Int.1 then {
            search_range(@Array<Int>.0, @Int.2, @Nat.2, @Nat.0)
          } else {
            search_range(@Array<Int>.0, @Int.2, @Nat.0 + 1, @Nat.1)
          }
        } else {
          let @Int = @Array<Int>.0[@Nat.1 - 1];
          if @Int.2 < @Int.3 && @Int.3 <= @Int.0 then {
            search_range(@Array<Int>.0, @Int.3, @Nat.0 + 1, @Nat.1)
          } else {
            search_range(@Array<Int>.0, @Int.3, @Nat.2, @Nat.0)
          }
        }
      }
    }
  }
}
```