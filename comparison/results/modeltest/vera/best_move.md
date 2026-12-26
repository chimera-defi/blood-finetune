```vera
private fn line_gap(@Array<Int>, @Int, @Nat, @Nat, @Nat -> @Int)
  requires(array_length(@Array<Int>.0) == 9)
  requires(@Nat.2 < 9 && @Nat.1 < 9 && @Nat.0 < 9)
  ensures(true)
  effects(pure)
{
  let @Int = @Array<Int>.0[@Nat.2];
  let @Int = @Array<Int>.0[@Nat.1];
  let @Int = @Array<Int>.0[@Nat.0];
  if @Int.2 == 0 && @Int.1 == @Int.3 && @Int.0 == @Int.3 then {
    @Nat.2
  } else {
    if @Int.1 == 0 && @Int.2 == @Int.3 && @Int.0 == @Int.3 then {
      @Nat.1
    } else {
      if @Int.0 == 0 && @Int.2 == @Int.3 && @Int.1 == @Int.3 then {
        @Nat.0
      } else {
        -1
      }
    }
  }
}

private fn prefer(@Int, @Int -> @Int)
  requires(true)
  ensures(true)
  effects(pure)
{
  if @Int.1 >= 0 then {
    @Int.1
  } else {
    @Int.0
  }
}

private fn completing_move(@Array<Int>, @Int -> @Int)
  requires(array_length(@Array<Int>.0) == 9)
  ensures(true)
  effects(pure)
{
  let @Int = prefer(
    line_gap(@Array<Int>.0, @Int.0, 0, 1, 2),
    prefer(
      line_gap(@Array<Int>.0, @Int.0, 3, 4, 5),
      line_gap(@Array<Int>.0, @Int.0, 6, 7, 8)));
  let @Int = prefer(
    line_gap(@Array<Int>.0, @Int.1, 0, 3, 6),
    prefer(
      line_gap(@Array<Int>.0, @Int.1, 1, 4, 7),
      line_gap(@Array<Int>.0, @Int.1, 2, 5, 8)));
  let @Int = prefer(
    line_gap(@Array<Int>.0, @Int.2, 0, 4, 8),
    line_gap(@Array<Int>.0, @Int.2, 2, 4, 6));
  prefer(@Int.2, prefer(@Int.1, @Int.0))
}

private fn first_empty(@Array<Int>, @Nat -> @Int)
  requires(array_length(@Array<Int>.0) == 9)
  requires(@Nat.0 <= 9)
  ensures(true)
  decreases(9 - @Nat.0)
  effects(pure)
{
  if @Nat.0 < 9 then {
    if @Array<Int>.0[@Nat.0] == 0 then {
      @Nat.0
    } else {
      first_empty(@Array<Int>.0, @Nat.0 + 1)
    }
  } else {
    -1
  }
}

public fn best_move(@Array<Int>, @Int -> @Int)
  requires(array_length(@Array<Int>.0) == 9)
  requires(@Int.0 == 1 || @Int.0 == 2)
  ensures(true)
  effects(pure)
{
  prefer(
    completing_move(@Array<Int>.0, @Int.0),
    prefer(
      completing_move(@Array<Int>.0, 3 - @Int.0),
      first_empty(@Array<Int>.0, 0)))
}
```