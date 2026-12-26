```vera
private fn rotated_cell(@Array<Array<Int>>, @Int, @Int, @Int -> @Int)
  requires(true)
  ensures(true)
  effects(pure)
{
  if @Int.2 == 0 then {
    @Array<Array<Int>>.0[@Int.1][@Int.0]
  } else {
    if @Int.2 == 1 then {
      @Array<Array<Int>>.0[array_length(@Array<Array<Int>>.0) - 1 - @Int.0][@Int.1]
    } else {
      if @Int.2 == 2 then {
        @Array<Array<Int>>.0[array_length(@Array<Array<Int>>.0) - 1 - @Int.1][array_length(@Array<Array<Int>>.0) - 1 - @Int.0]
      } else {
        @Array<Array<Int>>.0[@Int.0][array_length(@Array<Array<Int>>.0) - 1 - @Int.1]
      }
    }
  }
}

public fn rotate_square_k(@Array<Array<Int>>, @Int -> @Array<Array<Int>>)
  requires(true)
  ensures(true)
  effects(pure)
{
  let @Bool = array_all(
    @Array<Array<Int>>.0,
    fn(@Array<Int> -> @Bool) effects(pure) {
      array_length(@Array<Int>.0) == array_length(@Array<Array<Int>>.0)
    }
  );
  let @Int = ((@Int.0 % 4) + 4) % 4;
  if @Bool.0 then {
    array_map(
      array_range(0, array_length(@Array<Array<Int>>.0)),
      fn(@Int -> @Array<Int>) effects(pure) {
        array_map(
          array_range(0, array_length(@Array<Array<Int>>.0)),
          fn(@Int -> @Int) effects(pure) {
            rotated_cell(@Array<Array<Int>>.0, @Int.2, @Int.1, @Int.0)
          }
        )
      }
    )
  } else {
    []
  }
}
```