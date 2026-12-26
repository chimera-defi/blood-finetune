```vera
private fn row_seg(@Array<Array<Int>>, @Int, @Int, @Int -> @Array<Int>)
  requires(true)
  ensures(true)
  effects(pure)
{
  array_map(
    array_range(@Int.1, @Int.0),
    fn(@Int -> @Int) effects(pure) {
      @Array<Array<Int>>.0[@Int.3][@Int.0]
    }
  )
}

private fn col_seg(@Array<Array<Int>>, @Int, @Int, @Int -> @Array<Int>)
  requires(true)
  ensures(true)
  effects(pure)
{
  array_map(
    array_range(@Int.1, @Int.0),
    fn(@Int -> @Int) effects(pure) {
      @Array<Array<Int>>.0[@Int.0][@Int.3]
    }
  )
}

private fn peel(@Array<Array<Int>>, @Int, @Int, @Int -> @Array<Int>)
  requires(true)
  ensures(true)
  decreases(@Int.1)
  effects(pure)
{
  if @Int.1 <= 0 || @Int.0 <= 0 then {
    []
  } else {
    if @Int.1 == 1 then {
      row_seg(@Array<Array<Int>>.0, @Int.2, @Int.2, @Int.2 + @Int.0)
    } else {
      if @Int.0 == 1 then {
        col_seg(@Array<Array<Int>>.0, @Int.2, @Int.2, @Int.2 + @Int.1)
      } else {
        let @Array<Int> = row_seg(@Array<Array<Int>>.0, @Int.2, @Int.2, @Int.2 + @Int.0);
        let @Array<Int> = col_seg(@Array<Array<Int>>.0, @Int.2 + @Int.0 - 1, @Int.2 + 1, @Int.2 + @Int.1);
        let @Array<Int> = array_reverse(row_seg(@Array<Array<Int>>.0, @Int.2 + @Int.1 - 1, @Int.2, @Int.2 + @Int.0 - 1));
        let @Array<Int> = array_reverse(col_seg(@Array<Array<Int>>.0, @Int.2, @Int.2 + 1, @Int.2 + @Int.1 - 1));
        let @Array<Int> = array_concat(
          array_concat(@Array<Int>.3, @Array<Int>.2),
          array_concat(@Array<Int>.1, @Array<Int>.0)
        );
        array_concat(
          @Array<Int>.0,
          peel(@Array<Array<Int>>.0, @Int.2 + 1, @Int.1 - 2, @Int.0 - 2)
        )
      }
    }
  }
}

public fn spiral_order(@Array<Array<Int>> -> @Array<Int>)
  requires(true)
  ensures(true)
  effects(pure)
{
  if array_length(@Array<Array<Int>>.0) == 0 then {
    []
  } else {
    let @Int = array_fold(
      @Array<Array<Int>>.0,
      array_length(@Array<Array<Int>>.0[0]),
      fn(@Int, @Array<Int> -> @Int) effects(pure) {
        min(@Int.0, array_length(@Array<Int>.0))
      }
    );
    peel(@Array<Array<Int>>.0, 0, array_length(@Array<Array<Int>>.0), @Int.0)
  }
}
```