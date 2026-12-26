```vera
public fn count_word_occurrences(@String, @String -> @Nat)
  requires(true)
  ensures(true)
  effects(pure)
{
  let @String = string_lower(@String.0);
  let @Array<String> = string_words(string_lower(@String.2));
  let @Array<String> = array_filter(
    @Array<String>.0,
    fn(@String -> @Bool) effects(pure) {
      @String.0 == @String.1
    }
  );
  array_length(@Array<String>.0)
}
```