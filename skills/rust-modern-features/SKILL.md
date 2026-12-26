---
name: rust-modern-features
description: "Use when writing or reviewing Rust code to apply features stabilized up to Rust 1.101, or when asked which version a feature needs. Keywords: never type, !, Infallible, let chains, if let guard, cfg_select, assert_matches, trait upcasting, async closure, DropGuard, LazyLock, MSRV, rust-version, edition 2024, trim-paths, 新特性"
source: https://doc.rust-lang.org/stable/releases.html
disable-model-invocation: true
---

# Modern Rust (stable 1.101, edition 2024)

> Baseline: **Rust 1.101.0 (2026-12-24)**, `edition = "2024"`, `rust-version = "1.101"`.
> Verified against RELEASES.md and the 1.101 blog post. For anything newer → `rust-learner`.
> No newer edition than 2024 as of 1.101.
>
> `versions.md`: the never type, what each version added, what breaks when you upgrade, Cargo settings. `examples.md`: compiled examples.

## Rule

Write code for the declared MSRV. With `rust-version = "1.101"`, **use the idioms in the right column** —
don't reach for external crates or old workarounds when std/language now has it.

| Instead of | Write (since) |
|------------|---------------|
| `iter().position(..)` + two slices | `slice.split_once(\|x\| ..)` / `rsplit_once` (**1.101**) |
| `if i < v.len() { Some(v.remove(i)) }` | `v.try_remove(i)` (**1.101**) |
| `s.chars().collect::<Vec<_>>().into_iter()` to own the chars | `s.into_chars()` (**1.101**) |
| wrapper type only to format one `Debug` field | `debug_struct(..).field_with("x", \|f\| ..)`, `entry_with` (**1.101**) |
| `c_str.to_string_lossy()` only to print | `c_str.display()` (**1.101**) |
| `Mutex` or `unsafe impl Sync` around a value used only via `&mut` | `std::sync::SyncView` (**1.101**) |
| `[profile.*.package]` split to shrink one function | `#[optimize(size)]` / `speed` / `none` (**1.101**, a hint) |
| `(hi << n) \| (lo >> (BITS - n))` | `hi.funnel_shl(lo, n)` (**1.101**) |
| `std::convert::Infallible` / custom empty enum | `!` — `Result<T, !>`, `type Err = !` (**1.100**) |
| `match r { Ok(v) => v, Err(e) => match e {} }` | `let Ok(v) = r;` (irrefutable with `!`) |
| nested `if let` / `match` pyramids | let chains `if let Some(a) = x && let Ok(b) = f(a) && b > 0` (**1.88, edition 2024**) |
| `Some(x) if matches!(..)` + nested match in arm | `if let` guard: `Some(x) if let Ok(y) = parse(x) => ..` (**1.95**) |
| `cfg_if::cfg_if!` | `cfg_select! { unix => {..}, windows => {..}, _ => {..} }` (**1.95**) |
| `assert!(matches!(v, P))` | `use std::assert_matches;` then `assert_matches!(v, P)` / `debug_assert_matches!` (**1.96**, not in prelude) |
| `scopeguard` crate | `core::mem::DropGuard`; cancel with `DropGuard::dismiss(g)` (not a method) (**1.100**) |
| `allocator-api2` / nightly `allocator_api` | `Box::new_in`, `Vec::new_in`, `Vec::with_capacity_in` (**1.100**, only Box/Vec) |
| `lazy_static!` / `once_cell` | `LazyLock` / `LazyCell` / `OnceLock` (1.70/1.80); `get_mut`/`force_mut` (**1.94**) |
| `as_any()` hacks to go `&dyn Sub → &dyn Super` | trait upcasting coercion (**1.86**) |
| `split_at_mut` gymnastics for 2 indices | `slice.get_disjoint_mut([i, j])`, `HashMap::get_disjoint_mut` (**1.86**) |
| `retain` + collect-removed loops | `Vec/HashMap/HashSet/BTreeMap::extract_if` (1.87/1.88/1.91) |
| `if v.last()… { v.pop() }` | `Vec::pop_if` (**1.86**), `VecDeque::pop_front_if/pop_back_if` (**1.93**) |
| `windows(N)` + `try_into().unwrap()` | `array_windows::<N>()` (**1.94**), `as_chunks::<N>()` (**1.88**) |
| `checked_add(..).expect("overflow")` | `strict_add` & `strict_*` family (**1.91**) |
| `x % n == 0` (unsigned) | `x.is_multiple_of(n)` (**1.87**) |
| `c.set(c.get() + 1)` | `Cell::update(|v| v + 1)` (**1.88**), `Atomic*::update` (**1.95**) |
| `fs2`/`fd-lock` for file locks | `File::lock / try_lock / lock_shared / unlock` (**1.89**) |
| `os_pipe` crate | `std::io::pipe()` (**1.87**) |
| `opt.map_or(Default::default(), f)` | `map_or_default(f)` on `Option`/`Result` (**1.98**) |
| `s.strip_prefix(p).unwrap_or(s)` | `s.trim_prefix(p)` / `trim_suffix` (**1.100**) |
| moving out of a `Box` then re-allocating | `let (val, slot) = Box::take(boxed);` keeps the allocation as `Box<MaybeUninit<T>>` (**1.100**); `Box::map`/`Rc::map`/`Arc::map` |
| `b = !b` | `b.toggle()` (**1.100**) |
| hand-rolled `struct Wrapper` just for `Display` | `std::fmt::from_fn(|f| ..)` (**1.93**) |
| `itoa` crate for no-alloc int formatting | `core::fmt::NumBuffer` + `{int}::format_into` (**1.98**) |
| `#[cold]` helper fn to mark a branch | `core::hint::cold_path()` (**1.95**) |
| `std::i32::MAX`, `std::char::from_u32` | `i32::MAX`, `char::from_u32` (legacy modules deprecated 1.97/1.99) |
| `[0u8; 3]` with repeated length | `let a: [u8; _] = [0; 3];` inferred const args (**1.89**) |
| `Box<dyn Fn() -> Pin<Box<dyn Future>>>` | async closures `async \|x\| ..` + `impl AsyncFn(X) -> Y` (1.85) |
| implicit captures in RPIT | `impl Trait + use<'a, T>` precise capturing, also in traits (**1.87**) |
| `#[no_mangle]`, `extern "C" {}` | `#[unsafe(no_mangle)]`, `unsafe extern "C" {}` (edition 2024) |

## Still Unstable at 1.101 (do NOT use in production — Google style G.FEA.2)

`gen` blocks, `try` blocks, specialization / `min_specialization`, default field values, ergonomic clones / `use`
closures, return-type notation, `impl Trait` in associated types / TAIT, async drop, `async fn` in `dyn` traits,
`super let`, deref patterns, pin ergonomics, arbitrary self types, unsafe fields, `f16`/`f128`, `const` trait impls,
cargo-script frontmatter. Use the stable workarounds (`async-trait`/`trait-variant` for dyn async, boxing, etc.).

## Related Skills

| When | See |
|------|-----|
| Version questions beyond 1.101 / live data | rust-learner (rust-changelog agent) |
| Style & lint policy | coding-guidelines (`google-style.md`) |
| Error types (`!` vs `Infallible`) | mechanic-error-handling |
| Allocator API / custom allocation | design-performance, mechanic-resource |
| C-variadics, naked fns, `extern` | unsafe-checker |
