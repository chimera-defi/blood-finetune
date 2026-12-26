---
name: blood
description: Write, test and ship Blood code, or work on the Blood compiler. Use when a task touches `.blood` files, a `package.blood` or `workspace.blood`, a Blood store directory, `@derive`, the compiler under `compiler/`, or a Blood diagnostic that needs decoding.
---

# Blood

Store-backed `.blood` language (`.blood/store` else `.blood/store-main`; `--db DIR` / `$BLOOD_DB`). Verdicts auto-sync disk edits on the default branch unless `--frozen`.

- **Inner loop:** edit, then run `blood test` (skip `check`/`lint`; checks selected tests & what they reach — may skip untested code like `main()`).
- **Finish gate (once at end):** `blood check` + `blood lint` (plus `blood build` for binaries).
- **Compiler/repo work:** see `AGENTS.md`, `docs/compiler-workflow.md`, `docs/blood-style.md`, `docs/lexicon.md`.

> **Pre-alpha:** No back-compat before 1.0. Crypto (`std.crypto`, `std.hash` BLAKE3, `pkg/bls`, `pkg/jwt`, `pkg/kzg`, `pkg/merkle`, `pkg/secp256k1`) and TLS (`pkg/tls`, `pkg/tls/io`, `pkg/http/tls`) are unaudited — **not for production**.

The `v0.0.21` snapshot matches the syntax below.

## Write this

| Write | Not |
|---|---|
| `pub` exported items/fields; `priv` hidden | bare new items |
| `@derive(Copy)` / `linear struct` | `copy struct` |
| `let i: u64 = 0`; `i += 1` | `let mut` |
| `loop (i: u64 = 0) { ... continue(i + 1) }` | `recur(..)` |
| `provide { std.mem.Arena } { .. }` | `region { .. }` |
| `s.len()`, `v.len()`, `m.len()` | `s.len` |
| `get_view` / `get_cloned` (`get` fails, `[i]` traps) | `v.get(i)?` |
| `dbg(expr)` (stderr; banned in external deps) | ad-hoc prints |
| `std.sys.Stdio.write_out(s)?` (in `Host`) | `std.os.print` (needs FFI) |
| `pub fn main() -> u8`: the exit status | `std.os.exit(1)` (needs FFI) |
| `std.os.args()[0]`: the first argument, not the program's name | `std.os.args()[1]` |
| `.Some(x)`, `.None`, `.Ok(x)`, `.Err(e)` | `Option.Some { value: x }` |
| `f() catch { E { .. } => v }`, `f() ?? v` | `catch { _ => () }` |
| `f(mut x)`, `f(move x)` (dot `mut` is automatic) | `f(x)` for `mut`/`move` |
| `fn f(x: T) -> U needs { S } fails { E }` | `needs`/`fails` before `-> U` |
| `if x is .Some(v)`, `let .Some(v) = x else { return }` | 2-arm `match` -> `bool` |
| `std.u64.MAX`, `fail .NotFound` | `u64::MAX`, `fail MyErr.NotFound` |
| `'\n'`, `x + 1`, `[]`, `Map.new()` (omit inferred types) | `10u8`, `Vec.new<T>()` |
| `x.to_u64()`, `"hi $name (${u.age + 1})"`, `s.push(t)` | `as`, `"$u.age"`, `+` on `str` |
| `for i in 0..n`, `1..=n`; `match` guards `x if ...` | typed binder / range patterns |
| `xs.filter { x => x.ok }`, `A -> B`, `ensures { r => r > 0 }` | `\|x\|`, `\|A\| -> B` |

Closures (`v0.0.17`+): `retry() { ... }` for 0-arg; parens in `if`/`while`/`match`/`for` headers ([language.md](references/language.md#closures)). `@prelude` (`Vec`, `Option`, `Map`, `Ordering`, `NotFound`) resolves bare. Idioms: `std.mem.take`/`replace`, `Vec.replace`/`take`, `errdefer`/`defer`, `@ptr` FFI slices, `std.bytes.validate_utf8`, `to_str()` already owns, `r"..."`/`"""`, `@overflow(wrap)` for wrapping math only, `@budget(max_heap_allocs: 0)` in test wrappers, `.clear()` loop reuse. Omit trailing `;`.

## Everyday `std` signatures

Same as `blood guide std` (regen via `blood.drive.sync_skill_std_doc_main`):

<!-- BEGIN GENERATED: guide-std -->
```text
Blood std (exact sigs; params borrow unless mut/move; `blood map --sig std/FILE.blood`)
CLI: provide { std.sys.Host } { let a = std.os.args(); let b = std.bytes.Bytes.new(); let s = try { if a.len() > 0 { std.sys.Fs.read_text(a[0])? } else { while std.sys.Stdio.read_in(mut b)? > 0 {}; b.to_str()? } } catch { std.sys.IoError { .. } => "", std.Malformed { .. } => "" } }
str/std.text ("$x" "${e}"; .clone()->str; s[a..b]->view str traps utf8_boundary; see .chars()/.floor_char_boundary):
  .len()->u64 .byte(u64)->u8 .is_empty()->bool .starts_with(str)->bool .ends_with(str)->bool .contains(str)->bool
  .find(str)/.find_from(str,u64)->u64 fails { NotFound } mut .push(str)
  .trim()->str .split(str)->Vec<str> .lines()->Vec<str> .replace(str,str)->str
  std.text: join(Vec<str>,str)->str show<T:Show>(T)->str push_u64(mut s:str,u64) push_i64(mut s:str,i64)
  from_utf8(Vec<u8>)/from_utf8_slice([u8])->str fails { Malformed }
  .chars()->std.text.Chars (for c:u32) .is_char_boundary(u64)->bool .floor_char_boundary(u64)->u64 std.text.decode_char(str,u64)->std.text.Decoded
std.bytes.Bytes (auto-borrows [u8]; std.bytes.of_str(str)->Vec<u8>):
  Bytes.new()->Bytes Bytes.with_capacity(u64)->Bytes .len()->u64 .is_empty()->bool .view_of()->[u8]
  mut: .push_byte(u8) .push_str(str) .push_bytes([u8]) .push_u64(u64) .push_i64(i64) (decimal text)
  mut: .push_u{16,24,32,64}_{le,be} (raw bytes) .clear() .slice_mut(u64,u64)->[u8]
  .to_str()->str fails { Malformed } | Bytes.into_vec(move b:Bytes)->Vec<u8>
std.Vec<T> (prelude, no std.collections; auto-borrows [T]; v[i] traps):
  [] Vec.new<T>()->Vec<T> Vec.with_capacity<T>(u64)->Vec<T> .len()->u64 .is_empty()->bool .contains(T)->bool
  mut: .push(move x:T) .pop()->T fails { NotFound } .clear() .sort() .sort_by((T,T)->Ordering fails E) fails E
  .get(u64)->T fails { NotFound } .get_view(u64)->Option<view T> .get_cloned(u64)->Option<T>
  .slice(u64,u64)->Vec<T> .view_of()->[T] .items.slice_mut(u64,u64)->[T]
std.Map<K,V> & std.Set<T> (prelude; K/T: Eq+Hash; Map keeps insertion order until .remove; mut .shift_remove(K)->Option<V> keeps it):
  Map.new<K,V>()->Map<K,V> mut .insert(move k:K,move v:V) mut .remove(K)->Option<V> .len()->u64 .contains(K)->bool
  .get(K)->V fails { NotFound } .lookup(K)->Option<V> .get_view(K)->Option<view V> .keys_view()->[K] .for_each((K,V)->() fails E) fails E
  std.OrderedMap<K,V> (not prelude; keeps order on .remove): std.OrderedMap.new<K,V>() mut .insert(move k:K,move v:V) mut .remove(K)->Option<V> .get/.get_cloned/.get_view .for_each
  Set.new<T>()->Set<T> mut .insert(move x:T)->bool mut .remove(T)->bool .contains(T)->bool .len()->u64 .items_view()->[T]
std.num: parse_u64(str)->u64/parse_i64(str)->i64 fails { Malformed, std.Overflow } | parse_f64(str)->f64 fails { Malformed }
  min/max(move a:T,move b:T)->T clamp(move x:T,move lo:T,move hi:T)->T | .to_u64/i64/f64/u8()
Option<T> & Result<T,E> (try { f()? } catch { E{..}=>.. }; try f()->Result<T,E>):
  .Some(v)/.None o??fb let .Some(v)=o else{..} .is_some()->bool .is_none()->bool
  move o: .unwrap_or(move fb:T)->T .map((move T)->U fails E)->Option<U> fails E
  Result: ? propagates .is_ok()->bool .is_err()->bool | move r: .ok()->Option<T> .err()->Option<E>
std.sys.Fs (needs { std.sys.Fs }; in Host; all fail { std.sys.IoError }):
  read_text(str)->str fails { std.sys.IoError, Malformed } read(str)->Vec<u8> write(str,Vec<u8>) std.sys.write_text(str,str)
  list(str)->Vec<std.sys.DirEntry> exists(str)->bool make_dir_all(str) open(str,std.sys.OpenHow)->std.os.Fd close(move fd:std.os.Fd)
std.sys.Stdio/Env (in Host) | std.os (Libc NOT in Host):
  Stdio: read_in(mut b:std.bytes.Bytes)->u64 fails { std.sys.IoError } (0=EOF) write_out([u8]) fails { std.sys.IoError } eprintln(str)
  Env: var(str)->Option<str> arg(u64)->Option<str>
  std.os: args()->Vec<str> needs { std.sys.Env } | print/eprint(str) needs { std.os.Libc } fails { std.os.Errno } | env(str)->str needs { std.sys.Env } fails { NotFound }
std.json (@derive(std.Json)): encode<T:std.Json>(T)->str decode<T:std.Json>(str)->T fails { std.json.Bad }
  Cursor.new([u8])->Cursor .field(str)->Cursor fails { std.json.Bad } .as_u64()->u64 fails { std.json.Bad }
  format_pretty(str)/format_pretty_with(str,PrettyOptions)->str fails { std.json.Bad } encode_pretty_into<T:std.Json>(T,PrettyOptions,mut std.bytes.Bytes)
  push_str_with(mut std.bytes.Bytes,str,PutStrOptions) PrettyOptions{indent:u64=2,max_output:u64=0} PutStrOptions{escape_del:bool=false,escape_non_ascii:bool=false}
std.path: join(str,str)->str parent(str)->str fails { NotFound } normalize(str)->str relative(base:str,p:str)->str OsPath.from_str(str)->OsPath | cli.RawOperand
tests: std.r#test.TempDir.with_prefix(str)->TempDir needs { std.sys.Env, std.sys.Fs } fails { std.sys.IoError } .close(move t) needs { std.sys.Fs } fails { std.sys.IoError } | provide { std.sys.MemFs } | UI: pkg/ui/app ui.app.run
```
<!-- END GENERATED: guide-std -->

## Already Exists

Add a `Dep` instead of reimplementing (`blood guide packages` says what each one does):

- **Data:** `pkg/bsqlite` `pkg/sql` `pkg/pg` `pkg/kv` `pkg/parquet` `pkg/gguf` `pkg/git` `pkg/arrow` `pkg/bitmap` `pkg/cache` `pkg/graph` `pkg/redis` `pkg/sketch` `pkg/trie`
- **Formats:** `pkg/csv` `pkg/toml` `pkg/yaml` `pkg/xml` `pkg/md` `pkg/pdf` `pkg/svg` `pkg/mermaid` `pkg/binfmt` `pkg/proto` `pkg/config` `pkg/cbor` `pkg/msgpack` `pkg/semver`
- **Archives:** `pkg/brotli` `pkg/lz4` `pkg/xz` `pkg/zip` `pkg/tar` `pkg/snappy`
- **Net:** `pkg/http` `pkg/tls` `pkg/grpc` `pkg/quic` `pkg/jsonrpc` `pkg/jwt` `pkg/ratelimit`
- **Text:** `pkg/regex` `pkg/diff` `pkg/fuzzy` `pkg/syntax` `pkg/grammar` `pkg/tree_sitter` `pkg/ansi`
- **UI/media:** `pkg/ui` `pkg/tui` `pkg/terminal` `pkg/vt` `pkg/pty` `pkg/image` `pkg/audio` `pkg/flac` `pkg/ffv1` `pkg/color` `pkg/gpu` `pkg/shader` `pkg/materials` `pkg/motion` `pkg/noise`
- **Math/crypto/time:** `pkg/math` `pkg/blas` `pkg/uint` `pkg/kmeans` `pkg/bls` `pkg/kzg` `pkg/merkle` `pkg/secp256k1` `pkg/time` `pkg/timeline` `pkg/schedule` `pkg/decimal` `pkg/rational`
- **OS/tooling:** `pkg/core` `pkg/abi` `pkg/objc` `pkg/jni` `pkg/log` `pkg/pool` `pkg/walk` `pkg/watch` `pkg/verify` `pkg/metrics` `pkg/otel` `pkg/lua`

## A project

Needs **Clang 16+** (`$BLOOD_CC`); **macOS 15+** arm64, **Linux x86-64-v3**, or **Linux arm64** (optional archive). On Linux arm64, programs you build need Armv8.2 with dot product; `BLOOD_CPU=generic` drops that. Start: `blood new app && cd app && blood test`. Minimal manifest: `Package { name: "app" }`. Manifests, workspaces, `caps`, `std-store`: `blood guide packages`; C and `Ptr`: `blood guide ffi`; services and layers: `blood guide effects`.

## Ownership

- **Zero-RC 24B buffers:** `buf<T>` (`{ ptr, len, cap }`) and `str` (<=23B inline); `Vec`/`Box<T>` wrap one buffer; recursive enum cells are uniquely owned (stackless `.clone()`). No hidden refcounts/CoW.
- **Sharing:** `Shared<T>`, `Channel<T>`/`Sink<T>`, `std.sys.Waker` use atomic RC. `Shared<T>` is `linear` (`release*`, `try_unwrap_mutex`); call `x.share()` inside `fork { ... }`. Linear `Vec`: `Vec.new_linear<T>()`, `push_linear`/`pop_linear`, `drain_with`.
- **Modes:** bare borrows; `mut` exclusive; `move` takes ownership. Views do not keep buffers alive.

## Naming

No stutter (`csv.parse`), `Owner.Companion`, `Error`/`Owner.Error`/`FooError`, `Options`/`Config`, `as_`/`to_`/`into_`/`from_*`, `blood-lint.json` `{"lexicon": true}` -> `blood guide naming`.

## Pitfalls

- `Map`/`Set`/`OrderedMap` are unseeded (not HashDoS-safe); use `std.SecureMap` for untrusted keys.
- `//`/`///` only (`/* */` refused); one statement/line; empty block is `{}`. `for x in mut xs` forbids aliasing `xs`.
- Closures can't live in locals/fields; `layer` can't capture `mut` borrow. `defer` runs on structured exits (traps skip it).
- `callee_facts` is a cascade (fix first fault); annotate one side of untyped literals; `match` copies enum payloads (use flat non-`Copy` struct/`std.crypto.Secret` for `volatile_zero`); `blood test` exits `2` on zero matches. [traps.md](references/traps.md).

## The CLI

`blood --help` / `--help-all` / `blood VERB -h`. Piped output is compact. `check`, `test` (without `--update`), and `build` preserve files byte-for-byte. Non-test files run sibling `*_tests.blood` + 1-hop callers (widening if none match and none were refused). By default, a bare name picking `>500` tests, or widening by `>500`, needs `--all-reaching` (or `BLOOD_TEST_ALL_REACHING=1`). Outside `--list`, cache hits can lift the cap.

| Question | Command (`blood [--db DIR] [--store-branch NAME] ...`) |
|---|---|
| Start, learn, inspect | `new [PATH] [--name PKG] [--lib \| --workspace]` / `guide [topic\|list]` / `show [--sig \| --docs \| --callers \| --expanded] SYM...` |
| Bind the checkout | `load DIR` (a plain load checks the whole checkout) |
| Types, ownership and lints | `check [PATH\|SYM...]` / `lint [--fix [--dry-run]] [--dead [--entry NAME]...] [NAME\|FILE...]` |
| Signatures and structure | `map [PATH\|GLOB...] [--sig] [--docs] [--all] [--deps] [--outline] [--kind fn\|type\|trait\|impl\|test]` |
| Tests | `test [TARGET...] [-k TEXT] [--all-reaching] [--list] [--dev \| --release] [--guard[=underflow]] [--seed N \| --seeds N\|START:COUNT \| --fuzz N\|Ns \| --replay TOKEN] [--trials N] [--shrink-probes N] [--engine vm\|native] [--trace] [--timeout SEC\|TEST=SEC]... [--show-output] [--update] [--slowest N]` |
| Build and measure | `build [ENTRY] [-o OUT] [--dev] [--emit exe\|dylib\|cdylib\|staticlib\|ir] [--target TRIPLE]` / `build --std-store DIR` / `run [--dev \| --release] [--symbols] [--target TRIPLE] [ENTRY \| FILE.blood] [-- ARGS...]` / `bench [-k SUBSTR] [--compare REF]` / `profile ENTRY [--alloc] [--heap-live] [--compare TAG\|PATH]` |
| Packages, cache and toolchains | `pkg add\|remove\|update\|lock\|fetch\|why\|info` / `cache prune [--max-gb N] [--dry-run]` / `toolchain install <ver>\|list\|default <ver>\|use <ver>` / `update [--check] [--offline]` / `daemon start\|stop\|status\|serve [--stdio]` / `lsp` |

Global flags: `--db`, `--store-branch` (not `test`), `--json`, `--color`, `--no-color`, `--format=tty|compact|json`, `--frozen`, `--self-profile[-json]`, `--self-profile-trace`, `--all-errors`. `BLOOD_DAEMON=1` opts into resident daemon (`check`/`build`).

## Install

**Recommended (installer):**
- **macOS 15+ arm64 / Linux x86-64-v3 (glibc 2.27+):** check [Releases](https://github.com/anomalyco/blood/releases) for a matching latest-release archive, then download, inspect, and run `https://raw.githubusercontent.com/anomalyco/blood/HEAD/tools/install/install.sh` (`sh install.sh`). It installs `blood` and its precompiled `std-store` into `~/.blood` (SHA-256 verified, atomic staging). Then run `export PATH="$HOME/.blood/bin:$PATH"` and `blood --version`. Update later with `blood update` (`blood update --check` only checks; manages installs under `~/.blood/toolchains`).
- **Linux arm64 (glibc 2.27+):** `install.sh`, `blood update`, and downloads of missing pinned versions use the `linux-arm64` archive when a release has one.
- **Windows 10/11 x86-64-v3 (experimental in `0.x`):** requires PowerShell 7 (native projects also require Clang 16+, `lld-link`, MSVC C++ Build Tools, and the Windows SDK). If [Releases](https://github.com/anomalyco/blood/releases) has a Windows ZIP, download, inspect, and run `https://raw.githubusercontent.com/anomalyco/blood/HEAD/tools/install/install.ps1` (`pwsh -File install.ps1 -Version latest`), add `$env:LOCALAPPDATA\Programs\Blood\bin` to `PATH`, and run `blood --version`. Otherwise build from source (`docs/windows-bootstrap.md` in the Blood compiler repo).

**Manual verified archive install (into `~/.local/blood`):** one archive per host plus `SHA256SUMS.txt`; each archive holds `blood` and its precompiled `std-store`, which must stay together in `~/.local/blood`. No GitHub account or `gh` is needed:

```sh
(
  set -eu
  ver=0.0.21
  platform=$(uname -sm) || exit 1
  case "$platform" in
    "Darwin arm64") host=macos-arm64 ;;
    "Linux x86_64") host=linux-x86_64 ;;
    "Linux aarch64") host=linux-arm64 ;;
    *) echo "no prebuilt blood $ver for $platform" >&2; exit 1 ;;
  esac
  [ -n "$HOME" ] || exit 1
  dir="$HOME/.local/blood"
  if [ -e "$dir" ] || [ -L "$dir" ]; then echo "$dir already exists" >&2; exit 1; fi
  mkdir -p "$HOME/.local" || exit 1
  tmp=$(mktemp -d "$HOME/.local/blood.XXXXXX") || exit 1
  [ -n "$tmp" ] || exit 1
  cleanup() {
    rc=$?
    if [ ! -L "$tmp" ] && [ ! -L "$tmp/install" ] &&
       [ ! -L "$tmp/install/std-store" ] && [ -d "$tmp/install/std-store" ]; then
      find -P "$tmp/install/std-store" -type d -exec chmod u+w {} + || :
    fi
    rm -rf "$tmp" || :
    return "$rc"
  }
  trap cleanup EXIT
  archive="blood-$ver-$host.tar.gz"
  base="https://github.com/anomalyco/blood/releases/download/v$ver"
  curl -fsSL "$base/$archive" -o "$tmp/$archive" || exit 1
  curl -fsSL "$base/SHA256SUMS.txt" -o "$tmp/SHA256SUMS.txt" || exit 1
  (
    cd -- "$tmp" || exit 1
    grep "  $archive\$" SHA256SUMS.txt > archive.sha256 || exit 1
    if command -v sha256sum >/dev/null; then sha256sum -c archive.sha256 || exit 1
    else shasum -a 256 -c archive.sha256 || exit 1; fi
  ) || exit 1
  mkdir "$tmp/install" || exit 1
  tar -xzf "$tmp/$archive" -C "$tmp/install" || exit 1
  if [ ! -x "$tmp/install/blood" ] ||
     [ ! -s "$tmp/install/std-store/sysroot.k2" ]; then
    echo "expected blood and its standard library at the archive root" >&2
    exit 1
  fi
  mv "$tmp/install" "$dir" || exit 1
); [ $? -eq 0 ] && export PATH="$HOME/.local/blood:$PATH" && "$HOME/.local/blood/blood" --version
```

Intel macOS is a cross-compilation target only. `blood guide` prints a
canonical package, the workflow and the core laws on one screen.

## Where to read next

| Need | Read |
|---|---|
| One topic, offline | `blood guide packages\|ffi\|effects\|bytes\|concurrency\|testing\|ui\|perf` |
| A `std` function | The signatures above first. Then, inside a project, `blood map --sig 'std.text.*'` for a module, or `blood map --sig 'std.*gzip*'` to search by name |
| How one definition behaves | `blood show --docs std.sys.run_bytes std.time.parse_rfc3339`; for a type, plain `blood show` adds its fields or variants |
| What a package offers | Its `README.md` under `pkg/`, or `blood map --sig 'csv.*'` once it's added |
| A whole program | `examples/` |
| Language rules, errors, surprises | `references/{language,errors,traps}.md` |
| Style and naming | `blood guide style\|naming` |


# blood guide std
Blood std (exact sigs; params borrow unless mut/move; `blood map --sig std/FILE.blood`)
CLI: provide { std.sys.Host } { let a = std.os.args(); let b = std.bytes.Bytes.new(); let s = try { if a.len() > 0 { std.sys.Fs.read_text(a[0])? } else { while std.sys.Stdio.read_in(mut b)? > 0 {}; b.to_str()? } } catch { std.sys.IoError { .. } => "", std.Malformed { .. } => "" } }
str/std.text ("$x" "${e}"; .clone()->str; s[a..b]->view str traps utf8_boundary; see .chars()/.floor_char_boundary):
  .len()->u64 .byte(u64)->u8 .is_empty()->bool .starts_with(str)->bool .ends_with(str)->bool .contains(str)->bool
  .find(str)/.find_from(str,u64)->u64 fails { NotFound } mut .push(str)
  .trim()->str .split(str)->Vec<str> .lines()->Vec<str> .replace(str,str)->str
  std.text: join(Vec<str>,str)->str show<T:Show>(T)->str push_u64(mut s:str,u64) push_i64(mut s:str,i64)
  from_utf8(Vec<u8>)/from_utf8_slice([u8])->str fails { Malformed }
  .chars()->std.text.Chars (for c:u32) .is_char_boundary(u64)->bool .floor_char_boundary(u64)->u64 std.text.decode_char(str,u64)->std.text.Decoded
std.bytes.Bytes (auto-borrows [u8]; std.bytes.of_str(str)->Vec<u8>):
  Bytes.new()->Bytes Bytes.with_capacity(u64)->Bytes .len()->u64 .is_empty()->bool .view_of()->[u8]
  mut: .push_byte(u8) .push_str(str) .push_bytes([u8]) .push_u64(u64) .push_i64(i64) (decimal text)
  mut: .push_u{16,24,32,64}_{le,be} (raw bytes) .clear() .slice_mut(u64,u64)->[u8]
  .to_str()->str fails { Malformed } | Bytes.into_vec(move b:Bytes)->Vec<u8>
std.Vec<T> (prelude, no std.collections; auto-borrows [T]; v[i] traps):
  [] Vec.new<T>()->Vec<T> Vec.with_capacity<T>(u64)->Vec<T> .len()->u64 .is_empty()->bool .contains(T)->bool
  mut: .push(move x:T) .pop()->T fails { NotFound } .clear() .sort() .sort_by((T,T)->Ordering fails E) fails E
  .get(u64)->T fails { NotFound } .get_view(u64)->Option<view T> .get_cloned(u64)->Option<T>
  .slice(u64,u64)->Vec<T> .view_of()->[T] .items.slice_mut(u64,u64)->[T]
std.Map<K,V> & std.Set<T> (prelude; K/T: Eq+Hash; Map keeps insertion order until .remove; mut .shift_remove(K)->Option<V> keeps it):
  Map.new<K,V>()->Map<K,V> mut .insert(move k:K,move v:V) mut .remove(K)->Option<V> .len()->u64 .contains(K)->bool
  .get(K)->V fails { NotFound } .lookup(K)->Option<V> .get_view(K)->Option<view V> .keys_view()->[K] .for_each((K,V)->() fails E) fails E
  std.OrderedMap<K,V> (not prelude; keeps order on .remove): std.OrderedMap.new<K,V>() mut .insert(move k:K,move v:V) mut .remove(K)->Option<V> .get/.get_cloned/.get_view .for_each
  Set.new<T>()->Set<T> mut .insert(move x:T)->bool mut .remove(T)->bool .contains(T)->bool .len()->u64 .items_view()->[T]
std.num: parse_u64(str)->u64/parse_i64(str)->i64 fails { Malformed, std.Overflow } | parse_f64(str)->f64 fails { Malformed }
  min/max(move a:T,move b:T)->T clamp(move x:T,move lo:T,move hi:T)->T | .to_u64/i64/f64/u8()
Option<T> & Result<T,E> (try { f()? } catch { E{..}=>.. }; try f()->Result<T,E>):
  .Some(v)/.None o??fb let .Some(v)=o else{..} .is_some()->bool .is_none()->bool
  move o: .unwrap_or(move fb:T)->T .map((move T)->U fails E)->Option<U> fails E
  Result: ? propagates .is_ok()->bool .is_err()->bool | move r: .ok()->Option<T> .err()->Option<E>
std.sys.Fs (needs { std.sys.Fs }; in Host; all fail { std.sys.IoError }):
  read_text(str)->str fails { std.sys.IoError, Malformed } read(str)->Vec<u8> write(str,Vec<u8>) std.sys.write_text(str,str)
  list(str)->Vec<std.sys.DirEntry> exists(str)->bool make_dir_all(str) open(str,std.sys.OpenHow)->std.os.Fd close(move fd:std.os.Fd)
std.sys.Stdio/Env (in Host) | std.os (Libc NOT in Host):
  Stdio: read_in(mut b:std.bytes.Bytes)->u64 fails { std.sys.IoError } (0=EOF) write_out([u8]) fails { std.sys.IoError } eprintln(str)
  Env: var(str)->Option<str> arg(u64)->Option<str>
  std.os: args()->Vec<str> needs { std.sys.Env } | print/eprint(str) needs { std.os.Libc } fails { std.os.Errno } | env(str)->str needs { std.sys.Env } fails { NotFound }
std.json (@derive(std.Json)): encode<T:std.Json>(T)->str decode<T:std.Json>(str)->T fails { std.json.Bad }
  Cursor.new([u8])->Cursor .field(str)->Cursor fails { std.json.Bad } .as_u64()->u64 fails { std.json.Bad }
  format_pretty(str)/format_pretty_with(str,PrettyOptions)->str fails { std.json.Bad } encode_pretty_into<T:std.Json>(T,PrettyOptions,mut std.bytes.Bytes)
  push_str_with(mut std.bytes.Bytes,str,PutStrOptions) PrettyOptions{indent:u64=2,max_output:u64=0} PutStrOptions{escape_del:bool=false,escape_non_ascii:bool=false}
std.path: join(str,str)->str parent(str)->str fails { NotFound } normalize(str)->str relative(base:str,p:str)->str OsPath.from_str(str)->OsPath | cli.RawOperand
tests: std.r#test.TempDir.with_prefix(str)->TempDir needs { std.sys.Env, std.sys.Fs } fails { std.sys.IoError } .close(move t) needs { std.sys.Fs } fails { std.sys.IoError } | provide { std.sys.MemFs } | UI: pkg/ui/app ui.app.run


# blood guide language
# Blood Language

Each `.blood` file belongs to one package. `namespace a.b` runs to the next `namespace` or the file's end. No imports: write `p.thing`, or a bare `@prelude` name (`Vec`, `Option`, `Result`, `Map`, `Eq`). `//` and `///` only; omit `;`. Dot paths, never `::`.

## Definitions & visibility
`pub` exports; `priv` hides. Read `priv` fields in-package (std/compiler share); build, match and mutate at the type's home.
```blood
namespace shop.cart
pub struct Line { sku: str, qty: u64 = 1 }
@derive(Copy, Eq) pub enum Status { Open, Paid { at: u64 } }
pub fn Line.total(l: Line) -> u64 { l.qty * 3 }
```
A `T.f` that takes a `T` first is a method. Constructors: `T.new`, `T.from_*`, `T.open`.

## Types & ownership
- `u8..u64`, `i8..i64`, `f32`, `f64`, `bool`, `str`, `[T]`, `[T; N]`, `Vec<T>`, `Option<T>`, `Box<T>`, tuples `(A, B)` (`.0`/`.1`), `view T`.
- Strings: `"$name"`, or `"${user.name}"` for anything longer (`"$user.name"` is `user`, then the text `.name`); types need `Show`. `$$` is a dollar, `r#".."#` is raw, and `s.push(t)` appends (no `+`).
- Struct fields may have defaults; `Row { n: 6, ..old }` takes the rest from `old` (moving fields that aren't `Copy`), `Row { next, n: 0 }` shorthands a local. Recursive structs use `Vec`/`Box`; enums can recurse.
- Enums: `Shape.Pt(3, 4)` or `.Pt(3, 4)`; a sole named field sits at position 0 (`Option.Some(x)`, `.Ok(v)`, `.Err(e)`); multi-field use braces `.Note { tag: "ok" }`; units `.None`, `.Empty`. No bare `Some(x)`/`Ok(x)`: write `.Some(x)` where the type is known, else `Option.Some(x)`.
- `type Percent = u64 where self <= 100` traps on violation; `Percent.check(n)` -> `Option`.
- `let` is mutable (no `mut`). Params are read borrows unless `mut`/`move`; repeat at call sites (dot receiver `mut` automatic). `@derive(Copy)` copies; `linear` consumes once; others affine (move/`.clone()`).

## Pattern matching
`if x is .Some(v)`, `k is .A | .B`, `let .Some(v) = x else { return }`, `match x { .Some(v) if v > 0 => v, .Some(_) => 0, .None => 0 }`. `match` is exhaustive; `Row { a, .. }` skips the rest; no range/slice patterns; guards only read. `is` binds tighter than `??`.

## Loops
```blood
for i in 0..n { }     // or 1..=n
for x in xs { }       // borrow
for x in mut xs { }   // edit in place
for x in move xs { }  // consume Vec
loop (i: u64 = 0, acc: u64 = 0) {
    if i > n { break acc }
    continue(i + 1, acc + i)
}
```
`if`/`match` are expressions; `for` may take `else`; `break val` is the loop value; bare `break`/`return` yield `()`. Stateful loops end every path in `continue(..)`/`break`.

## Generics & traits
`fn twice<T>(x: T, f: T -> T from { f }) -> T { f(f(x)) }`. Type args infer from arguments and expected type; write explicit `<Line>` only when unconstrained. Plain `<T>` on `fn`/`impl`/`trait` requires `Discard`; `?Discard` accepts linear values. `struct`/`enum` headers have no implicit `Discard`; `<T: Discard>` opts in. `@derive(...)` writes impls; `==`/`!=` dispatch via `std.Eq`, `< <= > >=` via `std.Ord` (only operator traits; arithmetic built-in). `.clone()` is built in: never derive it, and never `impl` a structural trait (`std.Clone`, `std.Copy`, `Discard`). No `as`: write `x.to_u64()`.

## Functions, failures, closures
`fn f(x: T) -> U needs { S } fails { E }`: return type precedes `needs`/`fails`; optional `requires cond`, `ensures { r => cond }`. `fail .Bad { code: 42 }` picks the unique `fails` variant. `?` propagates, `??` defaults, `catch { E { .. } => v }` handles: name the variant of an enum error, join patterns with `|`, and pass other errors on with `_ => ?`. Closures are second-class (inline only): `xs.filter { x => x.ok }`, `{ (a: T, b: T) -> Ordering => b.n.cmp(a.n) }`; zero-arg `retry() { refresh() }` / `{ => refresh() }` (argument). Types: `A -> B` (bare read borrow, right-assoc), `() -> R`, `(A, B) -> R`, `(mut T) -> R`; clauses `from { ... }` then `fails E`.

See also: `blood guide std`, `blood guide ownership`, `blood guide effects`


# blood guide ownership
# Ownership and Memory

One writer or many readers, with **no lifetime syntax**: a place is a local or a path into one, and the checker works out where each view came from (its **origins**). There's no hidden reference counting, and you copy with `.clone()`. A slice `s[a..b]` is a view too, even as a `str`. You can return a slice of a borrowed parameter; to keep an owned `str`, in a field or a `Vec<str>`, write `s[a..b].clone()`.

## Words
- **Owner**: frees; `.clone()` duplicates. `.to_owned()` turns a `view str`/`view T` into an owner; a slice uses `.to_vec()`.
- **View**: read-only borrow (`let w = v[0]`); `view str`/`[T]` borrow storage; plain `str` owns, `-> view str` lends.
- **Holder**: holds a view (local, `view T` field, `Vec<view T>`, return); loan ends at last use.

## Call sites
| Param | Meaning |
|---|---|
| `x: T` | read borrow |
| `mut x: T` | exclusive borrow; may write |
| `move x: T` | takes ownership (`let File { fd, .. } = move f`) |

Write read param: `cannot_mutate_immutable_borrow`; move out: `moved_read_param`. `for x in move xs` items pass with or without `move`; sinks (`Vec.push`, `Map.insert`) store by `move`.

## Rules (refusal)
1. Call states access; direct arg-0 `mut` args evaluate first (`v.push(v.len())`), rest reserve (`call_aliases`, `aliased_call_arguments`).
2. `move s` is gone until reassigned (`use_after_move`). A field can move out alone; refill it before using the whole struct.
3. Loan ends at holder's last use.
4. Live view blocks writes to its place; sibling fields writable (`live_view`).
5. `mut` call conflicts only with places the callee changes.
6. `rows[i].n = ..` writes in place; `let r = rows[i]` views (`live_view`).
7. `mut` place empty between statements, full at exit (`mut_place_empty`).
8. Copy out of element, never move (`move_from_index`); plain bits move.
9. Returned view carries sources' origins (`from { a, b }` sets ceiling); locals cannot escape (`view_escapes`).
10. Arena slice confined to its `provide { std.mem.Arena }` block (`region_escape_return`).
11. `view T` field keeps lender live through holder move/clone.
12. `Vec<view str>` accepted (`std.text.split_views`); `Vec<str>` never views.
13. Closures second-class: pass literals directly (`second_class_closure`).
14. View cannot outlive its lender's block.

## Zero-RC buffers
- 64-bit `buf<T>` is 24B `{ ptr, len, cap }` (`Vec`); `Box<T>` is 8B. `str` is 24B, <=23 inline.
- No hidden refcounts/CoW. `Shared<T>`, `Channel<T>`/`Sink<T>`, `std.sys.Waker` use atomics. Recursive enum cells are headerless, uniquely owned, deep-copied on `.clone()`.
- Static (`cap == 0`) and borrowed text are never freed in place.
- `v[i]`, `v[i].field`, `for x in v`, `Map.get_view` view until last use, never an owner; `Map.get`/`Vec.get` clone, `get_view` borrows.

## Linear types
`linear` releases once (`linear_not_consumed`); `defer`/`errdefer` unwind in reverse on structured exits.
- `Shared<T>` is `linear`: `new`/`release`, `new_mutex`/`release_mutex`, `release_with(move x) { move v => ... }`. `x.share()` inside `fork { ... }`.
- Also linear: `std.os.Fd`, `DirFd`, `Task<T, E>`, `kv.KvDb`.
- `Option<linear T>`: `if x is .Some(v)` borrows a local unless `move x`; fresh linear `let .Some(v) = x else { return }`.
- `T: ?Discard`: `Vec.new_linear<T>()`, `push_linear`/`pop_linear`, `Vec.drain_with(move v) { move x => ... }`.
- Swap: `std.mem.take(mut x)`, `replace(mut x, move v)`, `Vec.replace`/`Vec.take`.

## Clone ladder
1. Borrow: `view`, `get_view`, `get_view_str`, `view_of`/`view_of_mut`.
2. `move` into a single-caller sink.
3. `.to_owned()`/`.to_vec()` own what a view shows; `.clone()` duplicates an owner.
`as_*` borrows, `to_*` copies, `into_*` consumes, `from_*` constructs. Views don't keep buffers alive; reuse `Vec`/`Bytes` with `.clear()`.

See also: `blood guide std`, `blood guide language`, `blood map --sig std.text.split_views`.


# blood guide effects
# Effects, Errors and Diagnostics

## Signatures

`fn f(x: T) -> U needs { S } fails { E }` — return first; tests infer `fails`.

- `needs { .. }`: services/bundles the body uses; never layer/value/fn (`effect_kind_mismatch`).
- `fails { .. }`: error types (struct/enum satisfying `Discard`; else `invalid_error_type`); a `fail` the row doesn't name is `unhandled_failure`.
- `service S default L`: `main` can't build an `L` that can fail or has params, `let` or `defer`/`errdefer`; tests write `provide`.

## Services and provide

Roots (`main`, tests) wire `provide { L } { .. }`, and `main` leaves what it provides itself out of its `needs`. Helpers need authority for host services (`service_wiring`).

```blood
test "clock" {
    provide { std.sys.Clock.Fixed } { assert std.sys.Clock.now() == 0 }
}
```

- One `provide` sorts deps and drops stateful layers LIFO. Wrapping layers (`layer S.Wrap: S needs { S }`) stack left to right above the base regardless of base position (`provide { S.Live, S.Auth, S.Log }` puts `S.Log` closest to the body).
- Single-service layers are bare (`S = L` disambiguates); `bundle B = { A, C }` groups layers; `provide { std.sys.Host }` is roots-only, lazy.
- Layers take `view`/`move` state (`mut`: `layer_captures_borrow`), may declare `fails`, bind `let` steps, and register `defer`/`errdefer` calls (one direct non-generic call, no nested args; `errdefer` cannot fail); ops narrow/omit the op's `fails`.

## Failures, `?`, `??`, try/catch

```blood
@derive(Copy, Show) struct TooBig { n: u64 }

fn checked(n: u64) -> u64 fails { TooBig } {
    if n > 100 { fail TooBig { n } } else { n }
}

fn use(x: u64) -> u64 {
    let a = try { checked(x)? } catch { TooBig { .. } => 100 }
    a + (checked(x) ?? 100)
}

pub fn main() -> u8 needs { std.sys.Stdio } {
    try { let _ = checked(200)?; 0 } catch { e => { std.sys.Stdio.eprintln("app: $e"); 1 } }
}
```

- `fail .NotFound`, `fail .Bad { code: 42 }`, `fail .Bad(42)` infer the type from the unique `fails` variant.
- `?` propagates; on Option/Result values it early-returns `.None`/`.Err(e)` when the fn returns that enum. `??` defaults a failure or `.None` (right-associative). `try f()`, or `try { .. }` with no `catch`, turns one error type into a `Result<T, E>`.
- `try { .. } catch { .. }`: name an enum error's variant; `|` joins patterns, even across error types; cover every failure or end `_ => ?` / `_ => v`. `SilentCatch`/`EmptyCatchSwallow` warn on dropping catch-alls or `()`/`""` arms.
- `catch` guards must be pure read-only: no assignment, mutation, move, `defer`, `fail`, or `needs` calls (`invalid_pattern_guard`).
- `main` returns `()` or its `u8` exit status. Uncaught failures print `blood failure:` and exit 1; catch them to say more.
- A last arm `e => ..` catches what the earlier arms leave. If that's one error type, `"$e"` prints it (with `Show`). If it's several, `e` can only be raised again (`fail e`), so give each type its own arm: `std.sys.IoError { path, kind } => ..`.

## defer and errdefer

```blood
fn write_line(path: str, line: str) -> () needs { std.sys.Fs } fails { std.sys.IoError } {
    let fd: std.os.Fd = std.sys.Fs.open(path, std.sys.OpenHow.Truncate)?
    defer std.sys.Fs.close_quiet(move fd)
    std.sys.Fs.write_all(fd, line)?
}
```

- `defer action` runs reverse on fallthrough, `return`, `?`, `fail`, `break`, `continue`; traps skip defers. `errdefer action`/`errdefer { .. }` runs only on failure and cannot fail.
- `defer close(move fd)?` propagates on normal exit; an existing failure wins during unwinding. Handle cleanup errors locally before returning a linear value, or the transfer is cancelled (`linear_not_consumed`).
- Jumping out of an action (including `?` early return) is `jump_out_of_defer`.

## Diagnostic codes

| Code | Raised when / fix |
|---|---|
| `unhandled_failure` | `try`/fn misses a failure: catch or add to `fails` |
| `unreachable_catch_arm` | arm for impossible failure: delete or fix body |
| `service_wiring` | `provide` capability fn cannot hold, or no provider: add `needs` or provide at root |
| `missing_provider` | layer needs unprovided service: add to same `provide` or `needs` one level up |
| `ambiguous_provider` / `provider_cycle` | duplicate provider / cyclic providers |

`blood --json check`: `ok` + sorted `diagnostics`.

See also: `blood guide language`, `blood guide ownership`, `blood guide traps`.


# blood guide bytes
# Bytes, Slices and Text

`[u8]` borrowed bytes, `Vec<u8>` owned, `std.bytes.Bytes` buffer, `str` UTF-8, `mut [u8]` writable. Slice helpers below are `std.bytes.*`.

## Views and slices
- `b"..."` is fixed `[u8; N]`, filling `Vec<u8>`/`[u8; N]`. Arrays, `str`, `Vec<T>`, `Bytes` auto-borrow to `[u8]` params (no `.view_of()`); `mut [T; N]` -> `mut [T]`.
- `d[a..b]`, `xs[..2]`, `xs[1..]`. `Bytes`: `Bytes.view_range(from, to)`, `b.slice_mut(from, to)` (`0, b.len()` = all). `[u8]` has `std.bytes` dot-calls, e.g. `d.find_byte(0, d.len(), '\n')`.

## Ownership and copies
One owner. 64-bit `buf<T>`: 24B `{ptr,len,cap}`; `str` 24B, up to 23B inline. Read params borrow; `.clone()` copies heap (inline/static is free); slices cannot outlive the lender; `Bytes` frees at scope exit.
- `d[a..b]`, `view_of()`: borrow. To write, `Vec`/`buf` have `view_of_mut()`, `Bytes` has `slice_mut(from, to)`.
- `Bytes.from_vec(move v)` / `b.into_vec()`: transfer, zero copy.
- `b.to_str()` / `to_str_range(a, b)`: validate UTF-8, owned `str`; fails `Malformed { at }`. `Bytes.into_str(move b)`: validates, transfers storage, no copy.
- `to_str(d)` / `std.text.from_utf8_slice(d)`: validate `fails { std.Malformed }`, copy. `std.text.from_utf8_lossy(d)`: owned `str`, invalid -> U+FFFD. `of_str(s)`: `str` -> bytes.

## Bytes and UTF-8
`Bytes.with_capacity(n)` has `len == 0`; `Bytes.zeroed(n)` zeroes `0..n`. `b.resize(new_len, fill)` fills new bytes; `clear()`. Append `push_byte`, `push_bytes(d[a..b])`, `push_str`, `push_u64`; read `view_of()`.
- `validate_utf8(d) fails { std.Malformed }`: no alloc, SIMD. `Fs.read_text` fails `Malformed` on non-UTF-8; use `from_utf8_lossy` or `[u8]`.

## Scan and compare
`[from, to)` needs `from <= to <= d.len()`: `find_byte(d, from, to, b)` and `find(d, from, to, needle)` return absolute `u64` or `to`.
- Lines: `let at: u64 = 0`; `while at < src.len()`; `let start = at`; `let end = next_line(src, mut at)`; read `src[start..end]` (strips LF and one CR, keeps empty lines; no alloc/needs/fails).
- `cmp(a, b) -> std.Ordering`, `common_prefix_len(a, b) -> u64`; `str` auto-borrows.

## Raw I/O
`std.os.filter(report)` needs `std.os.Libc`, fails `std.os.Errno`, and passes `fn report(d: [u8], mut out: Bytes)`. `Fs.read_into(path, mut data)?` appends a file (`data.clear()` to replace); `Stdio.write_out(out)?` / `write_err_bytes(out)?` write raw, no newline; those fail `std.sys.IoError`. `Stdio.read_all_bytes(cap: u64) -> Bytes` caps at `cap`, probing one byte over (`IoKind.Invalid` on excess).

## Reader, Writer, bind.Pack
`std.bytes.Reader.new(src)` borrows `[u8]` (zero alloc, `Copy`): `u8()`, `u{16,32,64}_{le,be}()`, `take(n) -> Option<[u8]>`, `skip(n) -> Option<()>`, `pos()`, `remaining()`. `take`/`skip` guard overflow, allow `0` at EOF, leave cursor on `.None`; copy bookmarks.
`Writer.new()` / `with_capacity(cap)`: `push_u8`, `push_u{16,32,64}_{le,be}`, `push_bytes`, `push_hex(x, width, std.enc.Case)`, `view_of() -> [u8]`, consuming `into_vec()`. No LEB128: use `binfmt` (`read_uleb128`/`read_sleb128` on `SpanCursor`; `push_uleb128`/`push_sleb128` on `ByteSink`).
`bind.Pack`: canonical unsigned varints for `u16`/`u32`/`u64` (rejects `80 00`, `std.Malformed`); ZigZag for `i8`–`i64` (`-1` = `0x01`, not LEB128 `0x7F`). In-place: `bind.varint_len(x)`, `bind.put_u64_varint(mut dst, at, x) -> u64`.

## Framing
`Vec<u8>`/`Bytes`: `push_u{16,32,64}_{le,be}(x)`, `put_u{16,32,64}_{le,be}(at, x)` (only within `0..len()`, else `bounds_check`). Frame: `let at = out.len()`, `out.push_u32_be(0)`, payload, `out.put_u32_be(at, length)`. `b.consume(count)` drops a prefix and moves the tail to 0 (all of it: O(1)); subtract `count` from offsets and `Span`s you saved.

See also: `blood guide std`, `blood guide effects`, `blood map --sig std/bytes.blood`


# blood guide testing
# Testing and Verification

## Tests and assertions

```blood
test "greets" { assert greet("blood") == "hello, blood" }
test "rt" (seed: u64) { provide { std.sys.MemFs } { assert round_trip()? == "hi" } }
```

- Tests in `*_tests.blood` (batch `"tests"`) allow `provide` and `?`.
- `(seed: u64)` runs seeds 0..7. `mut t: std.Tape` enables VM shrinking; native
  replays `std.tape.fresh(seed)` by seed. Both engines allocate strings.
- `assert` uses the built-in check in tests or with `std.test.Asserts` via `needs` or lexical
  `provide`; otherwise it traps. `==` can show both values. `Asserts.check` calls its layer.
- Helpers: `std.test.assert_eq(label, got, want)`, `fail_msg(label)`.
- `dbg(expr)` returns the value and prints to stderr (no-op on Wasm; stripped in
  `--release` with `dbg_in_release`). Use `std.Log` in deps (`dbg_in_external`).

## Test layers

- `std.r#test.TempDir` (linear disk): `new()`, `with_prefix(p)`, `new_in(base, p)` need
  `Fs` (first two also `Env`), fail `IoError`; `t.path()`, `t.join(rel)`,
  `close(move t)`, `keep(move t) -> str`.
- `provide { std.sys.MemFs }` keeps `std.sys.Fs` in memory; an owned
  `std.r#test.MemFs.new()` has `write`, `read_text`, `list`, `remove_tree`.
- Fresh state per `provide`: `std.sys.Clock.Test`, `Env.Test`, `Stdio.Capture`, steered through
  `Clock.TestControl`, `Env.TestControl`, `Stdio.CaptureControl`. Stateless: `Clock.Fixed`,
  `Stdio.{Null,BrokenPipe,Full}`, `Random.Fixed`, `Fs.Empty`.

## `blood test` flags

| Flag | Effect |
|---|---|
| `TARGET...` | Non-test file runs sibling `*_tests.blood` + 1-hop callers; `--all-reaching` widens. |
| `-k TEXT`, `--list` | Name filter; list only. |
| `--seeds START:COUNT`, `--seed S` | Sweep (`--seeds COUNT` = `0:COUNT`); refuses named plain tests; not with `--fuzz`/`--replay`. |
| `--fuzz N\|Ns` | VM candidate (N) or timed (Ns) search. |
| `--replay TOKEN` | Replay a `bt1_` token. |
| `--engine vm\|native` | Tape parameters and fibers need `vm`. `--dev` (-O0, default), `--release` (-O3), or `--guard` (rejects `--fuzz`). |
| `--trace TEST\|TOKEN` | One VM case (seeded TEST: `--seed S`): verdict, frames, last 256 events. |
| `--show-output`, `--slowest N`, `--last`, `--failed`, `--update` | Output; N slowest; saved report; rerun failures; `--update` may alter sources. |

No matching test exits `2`.

## `pkg/verify`

```blood
test "zigzag" {
    verify.property(seed: 494, trials: 200) { mut t =>
        let bits = t.draw<u64>()
        zigzag_decode(zigzag_encode(bits)) == bits
    }
}
```

- `verify.property(seed:, trials:) { mut t => ... }` / `verify.check` run tape properties
  (shrinking, `replay:`, `regress:`); `verify.compare` shrinks differential failures.
  `t.draw<T>()`, `pick(n)`, `uint_span(lo, hi)`, `vec(max, elem)`.
- `Model<S, A>`: `init`, `actions`, `step` (`Option<S>`), `check`. Bind once:
  `let sp = verify.spec<M, S, A>(model)`; drivers `explore`/`try_explore`,
  `liveness`/`try_liveness`, `conform`/`try_conform` (`Sut<S, A>`),
  `linearizable`/`try_linearizable`. `verify.simulate`/`simulate_with` need no model.
- The model drivers assert `.Proved` (`linearizable` with `replay` also takes `.Sampled`); `property`,
  `compare` and `sp.campaign` take either. `try_*`, `simulate` and `verify.campaign` assert nothing:
  call `proof.assert_ok()` or `explored.verdict.assert_proved()`. No valid trial is `.Unknown`. Mutation:
  `verify.breaks(mutant, proof, op: .Some(...), kind: .Some(...)).assert_caught()`,
  `verify.assert_all_break(checks)`.
- `Proof<A>`: `.Proved`, `.Bounded`, `.Sampled`, `.Violated`, `.Unknown`. Replay via
  `replay:`/`regress:`, `LinearOptions.replay`, `verify.replay_simulate`; CLI `--replay`
  needs an exact test root taking `(seed: u64)`.

See also: `blood guide std`, `blood map --sig 'verify.*'`.


# blood guide traps
# Traps, Gotchas and Current Gaps

## CLI and refusals
- `blood --json check` prints `{ ok, diagnostics }`. Outside a `package.blood` or `workspace.blood` tree, `check`/`test`/`build` exit 2 (JSON: `no_project`).
- `--frozen needs an accepted head`: run `blood check` first.

| Refusal | Fix |
|---|---|
| `untyped_literal` | Annotate/suffix: `let x: u64 = 5`, `5u64`. |
| `unbound_name`, `dot_call` | Check spelling. Use `.Some(x)`/`.None` for values. |
| `syntax_error` | No `/* */`; use `//`/`///`. `region`/`recur` are keywords: use `r#region`. Parenthesize trailing-brace closures in `if`/`while`/`for`/`match` headers. |
| `loop_arity_mismatch`, `infinite_loop_without_type` | `continue(..)` passes all state; `loop` needs `break`/`return`. |
| `moved_read_param`, `region_escape_return` | Read params need `move`/clone; views cannot outlive `provide { std.mem.Arena }`. |
| `totality_violation` | For `requires a < b` on `K: Ord`, `blood check` verifies the trait signature. At specialization, `build`/`run`/`test` must prove the concrete method terminates without effects. |
| `service_wiring` | Declare `fn f() needs { std.os.Libc }`. Use `provide` at the root or in a helper with the service. |

## Runtime traps
Traps: native `blood test` prints `blood trap: <code>` and exits 1. Built programs exit 101 on traps, 1 on uncaught failures.
- Checked: `+ - *` and unary `-` (`integer_overflow`), shift counts (`shift_out_of_bounds`), division (`division_by_zero`). `@overflow(wrap)` wraps arithmetic and masks shift counts; `/ 0` and signed `MIN / -1` still trap.
- Integer conversions never trap; a value that doesn't fit wraps: with `let n: i64 = -4`, `n.to_u64()` is 18446744073709551612. Limit it first: `std.num.max(n, 0).to_u64()`, or `std.num.clamp(n, 0, 255).to_u8()`. A float stops at the type's limits instead, and NaN gives 0.
- `bounds_check` (use `v.get(i)?`); contracts: `requires_violation`/`ensures_violation`; `assertion_failed` (native test: `blood failure: assert failed`); ownership: `empty_read`, `use_after_free`, `double_free`, `change_under_view`.
- `step_budget_exceeded`/`heap_budget_exceeded`/`buffer_copy_budget_exceeded` hit `max_steps`/`max_heap_allocs`/`max_buffer_copies`; put `@budget(max_heap_allocs: 0)` on a test wrapper, not a hot leaf.
- No guaranteed tail calls; use `loop` + `continue(...)`. Hostile keys can slow unseeded `Map`, `Set` and `std.OrderedMap`. Use `std.SecureMap<K, V>`.

## Clone and ownership traps
| Clones | Prefer |
|---|---|
| `Vec.append_cloned(mut v, more)` | `append_move(mut v, move more)` / `append_copy` |
| `Vec.slice(v, a, b)` | `v.view_of()[a..b]` / `v.slice_mut(a, b)` |
| `v.get(i)`, `find(p)`, `filter(k)` | `v.get_view(i)` / `v[i]`; `find_index(p)`; `retain(k)` |
| `Map.get`, `get_str`, `lookup*`; `std.OrderedMap.get`, `*_at` | `get_view(k)`, `get_view_str(key)`, `key_view_at(i)`, `value_view_at(i)` |
| `Map.keys/values/entries` | `keys_view()`, `values_view()`, `for_each`, `into_entries()` |

- `std.buf.get<T>` borrows/traps; `Vec.get`, `std.json.Value.get`/`at` clone: use `get_view`/`at_view`. `to_str()` is owned; drop `.clone()`.
- Avoid slice allocation: `let tail: view str = s[a..b]`.
- `for x in vec` borrows, `for x in move xs` owns. FIFO drain: `v.reverse()`, `v.pop()`; after `v[last]`, `v.truncate(last)`. No `move v[i]`: use `std.Vec.replace(mut v, i, move x)` / `std.Vec.take(mut v, i)`.

## Not here yet
- No imports: only `@prelude` items are bare; use full paths for `std`, `bind`, `cli`, `abi`, `ws`.
- No implicit sharing (`Box<T>` owns one value). No arithmetic overloads or `as`: `==`/`!=` use `std.Eq`, comparisons `std.Ord`; write `x.to_u8()`/`to_i64()`/`to_u64()`.
- No `Map.iter()` or `Vec.iter()`: use `for_each`, `Vec.map`/`filter`/`fold`.
- Second-class closures cannot name failures. Pass literals directly. Inline `Shared.with_mutex` callbacks may `fail`/`?` via `fails E`.
- No `String`/`Substring`: use `str` or `std.bytes.Bytes`. Binary encoding: `@derive(bind.Pack)`.

See also: `blood guide effects`, `blood guide language`, `blood guide std`
