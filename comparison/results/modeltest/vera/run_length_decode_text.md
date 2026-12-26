```vera
private fn digits_end(@String, @Int -> @Int)
  requires(@Int.0 >= 0)
  ensures(true)
  decreases(nat_to_int(string_length(@String.0)) - @Int.0)
  effects(pure)
{
  if @Int.0 < string_length(@String.0) && string_char_code(@String.0, @Int.0) >= 48 && string_char_code(@String.0, @Int.0) <= 57 then {
    digits_end(@String.0, @Int.0 + 1)
  } else {
    @Int.0
  }
}

private fn count_value(@String, @Int, @Int, @Int -> @Int)
  requires(@Int.2 >= 0)
  ensures(true)
  decreases(@Int.1 - @Int.2)
  effects(pure)
{
  if @Int.2 >= @Int.1 then {
    @Int.0
  } else {
    let @Int = min(@Int.0 * 10 + string_char_code(@String.0, @Int.2) - 48, 1000001);
    count_value(@String.0, @Int.3 + 1, @Int.2, @Int.0)
  }
}

private fn char_width(@Int -> @Int)
  requires(true)
  ensures(@Int.result >= 1 && @Int.result <= 4)
  effects(pure)
{
  if @Int.0 < 192 then {
    1
  } else {
    if @Int.0 < 224 then {
      2
    } else {
      if @Int.0 < 240 then {
        3
      } else {
        4
      }
    }
  }
}

private fn decode_runs(@String, @String, @String, @Int, @Int -> @Option<String>)
  requires(@Int.1 >= 0)
  ensures(true)
  decreases(nat_to_int(string_length(@String.2)) - @Int.1)
  effects(pure)
{
  if @Int.1 >= string_length(@String.2) then {
    Some(string_concat(@String.1, @String.0))
  } else {
    let @Int = @Int.1 + char_width(string_char_code(@String.2, @Int.1));
    let @Int = digits_end(@String.2, @Int.0);
    if @Int.0 <= @Int.1 || string_char_code(@String.2, @Int.1) == 48 then {
      None
    } else {
      let @Int = count_value(@String.2, @Int.1, @Int.0, 0);
      if @Int.3 + @Int.0 > 1000000 then {
        None
      } else {
        let @String = string_repeat(string_slice(@String.2, @Int.4, @Int.2), @Int.0);
        let @String = string_concat(@String.1, @String.0);
        if string_length(@String.0) > 1000 then {
          decode_runs(@String.4, string_concat(@String.3, @String.0), "", @Int.1, @Int.3 + @Int.0)
        } else {
          decode_runs(@String.4, @String.3, @String.0, @Int.1, @Int.3 + @Int.0)
        }
      }
    }
  }
}

public fn run_length_decode_text(@String -> @Option<String>)
  requires(true)
  ensures(true)
  effects(pure)
{
  decode_runs(@String.0, "", "", 0, 0)
}
```