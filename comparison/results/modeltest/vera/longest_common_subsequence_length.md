```vera
private fn add_byte(@Array<Int>, @Byte -> @Array<Int>)
  requires(true)
  ensures(true)
  effects(pure)
{
  let @Int = byte_to_int(@Byte.0);
  if @Int.0 >= 128 && @Int.0 < 192 && array_length(@Array<Int>.0) > 0 then {
    let @Int = array_length(@Array<Int>.0) - 1;
    array_append(array_slice(@Array<Int>.0, 0, @Int.0), @Array<Int>.0[@Int.0] * 256 + @Int.1)
  } else {
    array_append(@Array<Int>.0, @Int.0)
  }
}

private fn code_points(@String -> @Array<Int>)
  requires(true)
  ensures(true)
  effects(pure)
{
  array_fold(
    string_to_bytes(@String.0),
    array_range(0, 0),
    fn(@Array<Int>, @Byte -> @Array<Int>) effects(pure) {
      add_byte(@Array<Int>.0, @Byte.0)
    }
  )
}

private fn next_cell(@Array<Int>, @Array<Int>, @Array<Int>, @Int, @Int -> @Array<Int>)
  requires(true)
  ensures(true)
  effects(pure)
{
  if @Array<Int>.0[@Int.0] == @Int.1 then {
    array_append(@Array<Int>.2, @Array<Int>.1[@Int.0] + 1)
  } else {
    array_append(@Array<Int>.2, max(@Array<Int>.1[@Int.0 + 1], @Array<Int>.2[@Int.0]))
  }
}

private fn next_row(@Array<Int>, @Array<Int>, @Int -> @Array<Int>)
  requires(true)
  ensures(true)
  effects(pure)
{
  array_fold(
    array_range(0, array_length(@Array<Int>.0)),
    array_range(0, 1),
    fn(@Array<Int>, @Int -> @Array<Int>) effects(pure) {
      next_cell(@Array<Int>.0, @Array<Int>.2, @Array<Int>.1, @Int.1, @Int.0)
    }
  )
}

public fn longest_common_subsequence_length(@String, @String -> @Nat)
  requires(true)
  ensures(@Nat.result >= 0)
  effects(pure)
{
  let @Array<Int> = code_points(@String.1);
  let @Array<Int> = code_points(@String.0);
  let @Array<Int> = array_fold(
    @Array<Int>.1,
    array_map(
      array_range(0, array_length(@Array<Int>.0) + 1),
      fn(@Int -> @Int) effects(pure) { 0 }
    ),
    fn(@Array<Int>, @Int -> @Array<Int>) effects(pure) {
      next_row(@Array<Int>.0, @Array<Int>.1, @Int.0)
    }
  );
  option_unwrap_or(int_to_nat(@Array<Int>.0[array_length(@Array<Int>.0) - 1]), 0)
}
```