```vera
private fn relax(@Map<Nat, Nat>, @Nat, @Nat -> @Map<Nat, Nat>)
  requires(true)
  ensures(true)
  effects(pure)
{
  match map_get(@Map<Nat, Nat>.0, @Nat.1) {
    None -> map_insert(@Map<Nat, Nat>.0, @Nat.1, @Nat.0),
    Some(@Nat) -> if @Nat.0 >= @Nat.1 then {
      @Map<Nat, Nat>.0
    } else {
      map_insert(@Map<Nat, Nat>.0, @Nat.2, @Nat.1)
    }
  }
}

private fn add_item(@Map<Nat, Nat>, @Nat, @Nat, @Nat -> @Map<Nat, Nat>)
  requires(true)
  ensures(true)
  effects(pure)
{
  if @Nat.2 > @Nat.0 then {
    @Map<Nat, Nat>.0
  } else {
    array_fold(
      map_keys(@Map<Nat, Nat>.0),
      @Map<Nat, Nat>.0,
      fn(@Map<Nat, Nat>, @Nat -> @Map<Nat, Nat>) effects(pure) {
        if @Nat.0 + @Nat.3 <= @Nat.1 then {
          match map_get(@Map<Nat, Nat>.1, @Nat.0) {
            Some(@Nat) -> relax(@Map<Nat, Nat>.0, @Nat.1 + @Nat.4, @Nat.0 + @Nat.3),
            None -> @Map<Nat, Nat>.0
          }
        } else {
          @Map<Nat, Nat>.0
        }
      }
    )
  }
}

private fn process_items(@Array<Nat>, @Array<Nat>, @Nat, @Nat, @Map<Nat, Nat> -> @Map<Nat, Nat>)
  requires(true)
  ensures(true)
  decreases(array_length(@Array<Nat>.1) - @Nat.0)
  effects(pure)
{
  if @Nat.0 < array_length(@Array<Nat>.1) && @Nat.0 < array_length(@Array<Nat>.0) then {
    process_items(
      @Array<Nat>.1,
      @Array<Nat>.0,
      @Nat.1,
      @Nat.0 + 1,
      add_item(@Map<Nat, Nat>.0, @Array<Nat>.1[@Nat.0], @Array<Nat>.0[@Nat.0], @Nat.1)
    )
  } else {
    @Map<Nat, Nat>.0
  }
}

public fn knapsack_01_max_value_exact(@Array<Nat>, @Array<Nat>, @Nat -> @Option<Nat>)
  requires(true)
  ensures(true)
  effects(pure)
{
  let @Map<Nat, Nat> = map_insert(map_new(), 0, 0);
  let @Map<Nat, Nat> = process_items(@Array<Nat>.1, @Array<Nat>.0, @Nat.0, 0, @Map<Nat, Nat>.0);
  map_get(@Map<Nat, Nat>.0, @Nat.0)
}
```