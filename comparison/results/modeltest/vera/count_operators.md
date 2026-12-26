```vera
public fn count_operators(@String -> @Nat)
  requires(true)
  ensures(true)
  effects(pure)
{
  array_fold(
    string_chars(@String.0),
    0,
    fn(@Nat, @String -> @Nat) effects(pure) {
      if @String.0 == "+" || @String.0 == "-" || @String.0 == "*" || @String.0 == "/" then {
        @Nat.0 + 1
      } else {
        @Nat.0
      }
    }
  )
}
```