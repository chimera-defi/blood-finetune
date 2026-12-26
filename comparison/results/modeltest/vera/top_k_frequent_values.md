```vera
private fn count_of(@Map<Int, Int>, @Int -> @Int)
  requires(true)
  ensures(true)
  effects(pure)
{
  option_unwrap_or(map_get(@Map<Int, Int>.0, @Int.0), 0)
}

public fn top_k_frequent_values(@Array<Int>, @Nat -> @Array<Int>)
  requires(true)
  ensures(true)
  effects(pure)
{
  let @Map<Int, Int> = map_new();
  let @Map<Int, Int> = array_fold(
    @Array<Int>.0,
    @Map<Int, Int>.0,
    fn(@Map<Int, Int>, @Int -> @Map<Int, Int>) effects(pure) {
      let @Int = count_of(@Map<Int, Int>.0, @Int.0);
      map_insert(@Map<Int, Int>.0, @Int.1, @Int.0 + 1)
    }
  );
  let @Array<Int> = array_sort_by(
    map_keys(@Map<Int, Int>.0),
    fn(@Int, @Int -> @Ordering) effects(pure) {
      let @Int = count_of(@Map<Int, Int>.0, @Int.1);
      let @Int = count_of(@Map<Int, Int>.0, @Int.1);
      if @Int.1 > @Int.0 then {
        Less
      } else {
        if @Int.1 < @Int.0 then {
          Greater
        } else {
          compare(@Int.3, @Int.2)
        }
      }
    }
  );
  array_slice(@Array<Int>.0, 0, min(@Nat.0, array_length(@Array<Int>.0)))
}
```