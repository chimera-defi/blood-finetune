```vera
private data Search {
  MkSearch(Map<Nat, Nat>, Bool)
}

private fn relax_edge(@Nat, @Nat, @Nat, @Nat, @Search -> @Search)
  requires(true)
  ensures(true)
  effects(pure)
{
  if @Nat.2 < @Nat.3 && @Nat.1 <= 9223372036854775807 - @Nat.0 then {
    let @Nat = @Nat.0 + @Nat.1;
    match @Search.0 {
      MkSearch(@Map<Nat, Nat>, @Bool) -> match map_get(@Map<Nat, Nat>.0, @Nat.3) {
        None -> MkSearch(map_insert(@Map<Nat, Nat>.0, @Nat.3, @Nat.0), true),
        Some(@Nat) -> if @Nat.1 < @Nat.0 then {
          MkSearch(map_insert(@Map<Nat, Nat>.0, @Nat.4, @Nat.1), true)
        } else {
          @Search.0
        }
      }
    }
  } else {
    @Search.0
  }
}

private fn relax_vertex(@Nat, @Array<Nat>, @Array<Nat>, @Nat, @Search -> @Search)
  requires(true)
  ensures(true)
  effects(pure)
{
  match @Search.0 {
    MkSearch(@Map<Nat, Nat>, @Bool) -> match map_get(@Map<Nat, Nat>.0, @Nat.0) {
      None -> @Search.0,
      Some(@Nat) -> array_fold(
        array_range(0, min(array_length(@Array<Nat>.1), array_length(@Array<Nat>.0))),
        @Search.0,
        fn(@Search, @Int -> @Search) effects(pure) {
          relax_edge(@Nat.2, @Array<Nat>.1[@Int.0], @Array<Nat>.0[@Int.0], @Nat.0, @Search.0)
        }
      )
    }
  }
}

private fn run_rounds(@Nat, @Array<Array<Nat>>, @Array<Array<Nat>>, @Map<Nat, Nat>, @Nat -> @Map<Nat, Nat>)
  requires(true)
  ensures(true)
  decreases(@Nat.0)
  effects(pure)
{
  if @Nat.0 == 0 then {
    @Map<Nat, Nat>.0
  } else {
    let @Search = array_fold(
      array_range(0, min(array_length(@Array<Array<Nat>>.1), array_length(@Array<Array<Nat>>.0))),
      MkSearch(@Map<Nat, Nat>.0, false),
      fn(@Search, @Int -> @Search) effects(pure) {
        if @Int.0 < @Nat.1 then {
          relax_vertex(@Nat.1, @Array<Array<Nat>>.1[@Int.0], @Array<Array<Nat>>.0[@Int.0], @Int.0, @Search.0)
        } else {
          @Search.0
        }
      }
    );
    match @Search.0 {
      MkSearch(@Map<Nat, Nat>, @Bool) -> if @Bool.0 then {
        run_rounds(@Nat.1, @Array<Array<Nat>>.1, @Array<Array<Nat>>.0, @Map<Nat, Nat>.0, @Nat.0 - 1)
      } else {
        @Map<Nat, Nat>.0
      }
    }
  }
}

public fn weighted_shortest_path_distance(@Nat, @Array<Array<Nat>>, @Array<Array<Nat>>, @Nat, @Nat -> @Option<Nat>)
  requires(true)
  ensures(true)
  effects(pure)
{
  if @Nat.1 < @Nat.2 && @Nat.0 < @Nat.2 then {
    let @Map<Nat, Nat> = map_insert(map_new(), @Nat.1, 0);
    map_get(run_rounds(@Nat.2, @Array<Array<Nat>>.1, @Array<Array<Nat>>.0, @Map<Nat, Nat>.0, @Nat.2), @Nat.0)
  } else {
    None
  }
}
```