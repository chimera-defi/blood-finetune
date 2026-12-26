```vera
private fn unit_rank(@Nat -> @Int)
  requires(true)
  ensures(@Int.result >= 0 && @Int.result <= 4)
  effects(pure)
{
  if @Nat.0 == 100 then {
    4
  } else {
    if @Nat.0 == 104 then {
      3
    } else {
      if @Nat.0 == 109 then {
        2
      } else {
        if @Nat.0 == 115 then {
          1
        } else {
          0
        }
      }
    }
  }
}

private fn unit_seconds(@Nat -> @Int)
  requires(true)
  ensures(@Int.result >= 1 && @Int.result <= 86400)
  effects(pure)
{
  if @Nat.0 == 100 then {
    86400
  } else {
    if @Nat.0 == 104 then {
      3600
    } else {
      if @Nat.0 == 109 then {
        60
      } else {
        1
      }
    }
  }
}

-- Int slots: position, current number, last unit rank, total.
-- The Bool records whether the current number has any digits.
private fn scan(@String, @Int, @Int, @Bool, @Int, @Int -> @Option<Int>)
  requires(@Int.3 >= 0 && @Int.2 >= 0 && @Int.0 >= 0)
  ensures(true)
  decreases(string_length(@String.0) - @Int.3)
  effects(pure)
{
  if @Int.3 >= string_length(@String.0) then {
    if @Bool.0 || @Int.1 == 5 then {
      None
    } else {
      Some(@Int.0)
    }
  } else {
    let @Nat = string_char_code(@String.0, @Int.3);
    if @Nat.0 >= 48 && @Nat.0 <= 57 then {
      if @Int.2 > (9223372036854775807 - (@Nat.0 - 48)) / 10 then {
        None
      } else {
        scan(@String.0, @Int.3 + 1, @Int.2 * 10 + (@Nat.0 - 48), true, @Int.1, @Int.0)
      }
    } else {
      if !@Bool.0 || unit_rank(@Nat.0) == 0 || unit_rank(@Nat.0) >= @Int.1 then {
        None
      } else {
        if @Int.2 > (9223372036854775807 - @Int.0) / unit_seconds(@Nat.0) then {
          None
        } else {
          scan(@String.0, @Int.3 + 1, 0, false, unit_rank(@Nat.0), @Int.0 + @Int.2 * unit_seconds(@Nat.0))
        }
      }
    }
  }
}

public fn parse_duration(@String -> @Option<Int>)
  requires(true)
  ensures(true)
  effects(pure)
{
  scan(@String.0, 0, 0, false, 5, 0)
}
```