```vera
public fn frequency_report_lines(@String -> @Array<String>)
  requires(true)
  ensures(true)
  effects(pure)
{
  let @Array<String> = string_words(string_lower(@String.0));
  let @Map<String, Nat> = map_new();
  let @Map<String, Nat> = array_fold(
    @Array<String>.0,
    @Map<String, Nat>.0,
    fn(@Map<String, Nat>, @String -> @Map<String, Nat>) effects(pure) {
      let @Nat = option_unwrap_or(map_get(@Map<String, Nat>.0, @String.0), 0);
      map_insert(@Map<String, Nat>.0, @String.0, @Nat.0 + 1)
    }
  );
  let @Array<String> = array_sort_by(
    map_keys(@Map<String, Nat>.0),
    fn(@String, @String -> @Ordering) effects(pure) {
      let @Nat = option_unwrap_or(map_get(@Map<String, Nat>.0, @String.1), 0);
      let @Nat = option_unwrap_or(map_get(@Map<String, Nat>.0, @String.0), 0);
      match compare(@Nat.0, @Nat.1) {
        Less -> Less,
        Greater -> Greater,
        Equal -> compare(@String.1, @String.0)
      }
    }
  );
  array_map(
    @Array<String>.0,
    fn(@String -> @String) effects(pure) {
      let @Nat = option_unwrap_or(map_get(@Map<String, Nat>.0, @String.0), 0);
      string_concat(@String.0, string_concat(" ", nat_to_string(@Nat.0)))
    }
  )
}
```