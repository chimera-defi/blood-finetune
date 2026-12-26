```vera
private fn roman_digit(@Nat -> @Int)
  requires(true)
  ensures(true)
  effects(pure)
{
  if @Nat.0 == 73 then {
    1
  } else {
    if @Nat.0 == 86 then {
      5
    } else {
      if @Nat.0 == 88 then {
        10
      } else {
        if @Nat.0 == 76 then {
          50
        } else {
          if @Nat.0 == 67 then {
            100
          } else {
            if @Nat.0 == 68 then {
              500
            } else {
              if @Nat.0 == 77 then {
                1000
              } else {
                0
              }
            }
          }
        }
      }
    }
  }
}

private fn digit_at(@String, @Nat -> @Int)
  requires(true)
  ensures(true)
  effects(pure)
{
  if @Nat.0 < string_length(@String.0) then {
    roman_digit(string_char_code(@String.0, @Nat.0))
  } else {
    0
  }
}

private fn roman_loop(@String, @Nat, @Int -> @Int)
  requires(@Nat.0 <= string_length(@String.0))
  ensures(true)
  decreases(string_length(@String.0) - @Nat.0)
  effects(pure)
{
  if @Nat.0 < string_length(@String.0) then {
    let @Int = digit_at(@String.0, @Nat.0);
    let @Int = digit_at(@String.0, @Nat.0 + 1);
    if @Int.1 == 0 then {
      0
    } else {
      if @Int.1 < @Int.0 then {
        roman_loop(@String.0, @Nat.0 + 1, @Int.2 - @Int.1)
      } else {
        roman_loop(@String.0, @Nat.0 + 1, @Int.2 + @Int.1)
      }
    }
  } else {
    @Int.0
  }
}

public fn roman_to_int(@String -> @Int)
  requires(true)
  ensures(true)
  effects(pure)
{
  roman_loop(@String.0, 0, 0)
}
```