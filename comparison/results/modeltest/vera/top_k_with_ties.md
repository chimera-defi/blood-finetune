```vera
public fn top_k_with_ties(@Array<Int>, @Nat -> @Array<Int>)
  requires(true)
  ensures(true)
  effects(pure)
{
  let @Array<Int> = array_sort_by(
    @Array<Int>.0,
    fn(@Int, @Int -> @Ordering) effects(pure) {
      compare(@Int.0, @Int.1)
    }
  );
  if @Nat.0 == 0 then {
    []
  } else {
    if @Nat.0 >= array_length(@Array<Int>.0) then {
      @Array<Int>.0
    } else {
      let @Int = @Array<Int>.0[@Nat.0 - 1];
      array_filter(
        @Array<Int>.0,
        fn(@Int -> @Bool) effects(pure) {
          @Int.0 >= @Int.1
        }
      )
    }
  }
}
```