```vera
private data Acc {
  MkAcc(Int, String)
}

private fn forward_step(@Acc, @String -> @Acc)
  requires(true)
  ensures(true)
  effects(pure)
{
  match @Acc.0 {
    MkAcc(@Int, @String) ->
      if @String.1 == ")" && @Int.0 <= 0 then {
        MkAcc(@Int.0, @String.0)
      } else {
        if @String.1 == "(" then {
          MkAcc(@Int.0 + 1, string_concat(@String.0, @String.1))
        } else {
          if @String.1 == ")" then {
            MkAcc(@Int.0 - 1, string_concat(@String.0, @String.1))
          } else {
            MkAcc(@Int.0, string_concat(@String.0, @String.1))
          }
        }
      }
  }
}

private fn backward_step(@Acc, @String -> @Acc)
  requires(true)
  ensures(true)
  effects(pure)
{
  match @Acc.0 {
    MkAcc(@Int, @String) ->
      if @String.1 == "(" && @Int.0 <= 0 then {
        MkAcc(@Int.0, @String.0)
      } else {
        if @String.1 == ")" then {
          MkAcc(@Int.0 + 1, string_concat(@String.1, @String.0))
        } else {
          if @String.1 == "(" then {
            MkAcc(@Int.0 - 1, string_concat(@String.1, @String.0))
          } else {
            MkAcc(@Int.0, string_concat(@String.1, @String.0))
          }
        }
      }
  }
}

private fn acc_text(@Acc -> @String)
  requires(true)
  ensures(true)
  effects(pure)
{
  match @Acc.0 {
    MkAcc(@Int, @String) -> @String.0
  }
}

public fn remove_min_parentheses(@String -> @String)
  requires(true)
  ensures(true)
  effects(pure)
{
  let @Acc = array_fold(
    string_chars(@String.0),
    MkAcc(0, ""),
    fn(@Acc, @String -> @Acc) effects(pure) {
      forward_step(@Acc.0, @String.0)
    }
  );
  let @Array<String> = array_reverse(string_chars(acc_text(@Acc.0)));
  let @Acc = array_fold(
    @Array<String>.0,
    MkAcc(0, ""),
    fn(@Acc, @String -> @Acc) effects(pure) {
      backward_step(@Acc.0, @String.0)
    }
  );
  acc_text(@Acc.0)
}
```