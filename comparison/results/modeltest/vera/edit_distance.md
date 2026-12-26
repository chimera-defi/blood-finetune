```vera
private fn code_points(@String -> @Array<Int>)
  requires(true)
  ensures(true)
  effects(pure)
{
  let @Array<Int> = [];
  array_fold(
    string_to_bytes(@String.0),
    @Array<Int>.0,
    fn(@Array<Int>, @Byte -> @Array<Int>) effects(pure) {
      let @Int = byte_to_int(@Byte.0);
      if @Int.0 >= 128 && @Int.0 < 192 && array_length(@Array<Int>.0) > 0 then {
        array_append(
          array_slice(@Array<Int>.0, 0, array_length(@Array<Int>.0) - 1),
          @Array<Int>.0[array_length(@Array<Int>.0) - 1] * 256 + @Int.0
        )
      } else {
        array_append(@Array<Int>.0, @Int.0)
      }
    }
  )
}

private fn next_row(@Array<Int>, @Array<Int>, @Int -> @Array<Int>)
  requires(array_length(@Array<Int>.1) > 0)
  ensures(true)
  effects(pure)
{
  array_fold(
    array_range(0, array_length(@Array<Int>.0)),
    [@Array<Int>.1[0] + 1],
    fn(@Array<Int>, @Int -> @Array<Int>) effects(pure) {
      let @Int = if @Array<Int>.1[@Int.0] == @Int.1 then {
        0
      } else {
        1
      };
      array_append(
        @Array<Int>.0,
        min(
          min(@Array<Int>.0[@Int.1] + 1, @Array<Int>.2[@Int.1 + 1] + 1),
          @Array<Int>.2[@Int.1] + @Int.0
        )
      )
    }
  )
}

public fn edit_distance(@String, @String -> @Int)
  requires(true)
  ensures(true)
  effects(pure)
{
  let @Array<Int> = code_points(@String.1);
  let @Array<Int> = code_points(@String.0);
  let @Array<Int> = array_fold(
    @Array<Int>.1,
    array_range(0, array_length(@Array<Int>.0) + 1),
    fn(@Array<Int>, @Int -> @Array<Int>) effects(pure) {
      if array_length(@Array<Int>.0) > 0 then {
        next_row(@Array<Int>.0, @Array<Int>.1, @Int.0)
      } else {
        @Array<Int>.0
      }
    }
  );
  @Array<Int>.0[array_length(@Array<Int>.1)]
}
```