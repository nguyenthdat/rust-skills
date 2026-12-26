# Rust 1.86 to 1.101: Details

## The Never Type `!` (stable in 1.100)

```rust
use std::convert::Infallible;
use std::str::FromStr;

struct Name(String);

impl FromStr for Name {
    type Err = !;                       // was: Infallible
    fn from_str(s: &str) -> Result<Self, !> { Ok(Name(s.to_owned())) }
}

fn into_ok<T>(r: Result<T, !>) -> T {
    let Ok(v) = r;                      // irrefutable: Err(!) is uninhabited
    v
}

fn same(x: Infallible) -> ! { x }       // Infallible is now `type Infallible = !;`
```

Key facts:
- `!` is a first-class type: usable in generics, fields, `Result<T, !>`, `Vec<!>`, associated types.
- `std::convert::Infallible` is now **a type alias for `!`** — existing `Infallible` APIs accept `!` and vice-versa.
- `unused_must_use` doesn't fire on `Result<(), !>` (1.92); `Result<T, !>` is treated like `T` for `must_use` (1.97).
- `!` implements `AsRef<T>`/`AsMut<T>` (1.100) besides the usual traits.
- In new code prefer writing `!`; `Infallible` remains valid for older MSRVs.

### Breaking change: never-type fallback is `!` in **all editions** (1.100)

An unconstrained inference variable produced by a diverging expression used to fall back to `()`; now it's `!`.

```rust
fn create<T: Default>() -> Result<T, String> { Ok(T::default()) }

fn run() -> Result<(), String> {
    create()?;          // ❌ 1.100: error[E0277]: the trait bound `!: Default` is not satisfied
    create::<()>()?;    // ✅ annotate the type explicitly
    Ok(())
}
```
Fix pattern: **annotate the type** (`::<()>`, `let _: () = ..`). This was warned since 1.89 (incl. dependencies)
and deny-by-default since 1.92 (`dependency_on_unit_never_type_fallback`, `never_type_fallback_flowing_into_unsafe`).
Also watch: new `unreachable_code` warnings after expressions that now have type `!`.

## Language Features by Version (1.86 → 1.101)

| Version (date) | Language / compiler | Notable std / tooling |
|---|---|---|
| **1.86** (2025-04-03) | trait upcasting; `#[target_feature]` on safe fns | `get_disjoint_mut`, `Vec::pop_if`, `OnceLock::wait` |
| **1.87** (2025-05-15) | `use<..>` in trait RPITIT; `asm_goto` | `io::pipe`, `Vec::extract_if`, `is_multiple_of`, `cast_signed/unsigned` |
| **1.88** (2025-06-26) | **let chains** (2024); **naked fns** `#[unsafe(naked)]`; `cfg(true/false)` | `Cell::update`, `as_chunks`, `HashMap::extract_if`; Cargo cache auto-GC |
| **1.89** (2025-08-07) | inferred const args `_`; `repr(u128/i128)`; AVX-512; lint `mismatched_lifetime_syntaxes` | `File::lock`, `Result::flatten`, `NonNull::from_ref` |
| **1.90** (2025-09-18) | `lld` default on x86_64 Linux | `checked_sub_signed`; `cargo publish --workspace` |
| **1.91** (2025-10-30) | aarch64 Windows Tier 1; lints `dangling_pointers_from_locals` | `strict_*` arithmetic, `Path::file_prefix`, `Duration::from_mins/hours`, `BTreeMap::extract_if`; `build.build-dir` |
| **1.92** (2025-12-11) | never-type fallback lints → **deny** | `RwLockWriteGuard::downgrade`, `Box::new_zeroed` |
| **1.93** (2026-01-22) | `#[cfg]` on `asm!` lines; `deref_nullptr` → deny | `fmt::from_fn`, `Vec::into_raw_parts`, `VecDeque::pop_*_if` |
| **1.94** (2026-03-05) | `unused_visibilities` lint; std macros via prelude | `array_windows`, `LazyLock::get_mut`, `Peekable::next_if_map`; Cargo config `include`, TOML 1.1 |
| **1.95** (2026-04-16) | **`if let` guards**; **`cfg_select!`** | `hint::cold_path`, `Atomic*::update`, `Vec::push_mut`, `core::range` |
| **1.96** (2026-05-28) | never coerced in tuples | **`std::assert_matches::assert_matches!`**, new `core::range::Range*` (Copy) types |
| **1.97** (2026-07-09) | v0 symbol mangling default; `pin!` no deref-coercion | int `bit_width`/`highest_one`; `std::char` consts deprecated; Cargo **`build.warnings`** |
| **1.98** (2026-08-20) | `repr(transparent)` stricter; lint `c_void_returns` | `map_or_default`, `NumBuffer`/`format_into`, algebraic floats, `str::substr_range` |
| **1.99** (2026-10-01) | **C-variadic fn definitions**; attr macros on `mod foo;` | `Vec::into_parts/from_parts`, `Box::into_non_null`, `fs::set_times`; legacy int modules deprecated; Cargo `debug` profile |
| **1.100** (2026-11-12) | **never type `!`**; fallback `!` in all editions; **allocator API** (Box/Vec); `extern "custom"`; `box` patterns removed | `mem::DropGuard`, `bool::toggle`, `Box::take`, `Box/Rc/Arc::map`, `trim_prefix/suffix`, `Vec::from_fn`; **`[lints.cargo]`** (`unused_dependencies`), `min-publish-age` cooldowns |
| **1.101** (2026-12-24) | `#[optimize(..)]`; `Fn` traits for safe fns of any ABI; `#[inline(always)]` with `#[target_feature]`; lint `let_underscore_drop_guard` | `slice::split_once`, `Vec::try_remove`, `String::into_chars`, `SyncView`, `Debug*::field_with`, `funnel_shl/shr`, `NonZero` slice/array conversions, `CStr::display`; Cargo **`trim-paths`**, `build.profile`, `install.profile` |

### Watch out when moving to 1.101

- `let _ = DropGuard::new(..)` runs the cleanup at once. Bind it: `let _guard = ..` (new lint).
- `#[cfg]` on an expression is rejected if removing the expression would leave invalid syntax.
- A match guard can no longer change the matched place by assigning to its fields.
- `OUT_DIR` is no longer set in `cargo run`. Use `env!("OUT_DIR")` at compile time.
- Cargo fetches git dependencies with the `git` CLI when it is installed (`net.git-fetch-with-cli = false` to go back).
- `std::vec::from_elem` is deprecated: write `vec![x; n]`.

## Cargo.toml Baseline (1.101)

```toml
[package]
edition = "2024"
rust-version = "1.101"

[lints.rust]
unsafe_code = "warn"
missing_docs = "warn"            # libraries

[lints.clippy]
all = { level = "warn", priority = -1 }
pedantic = { level = "warn", priority = -1 }

[lints.cargo]                    # Cargo lint system (1.100)
unused_dependencies = "warn"

[profile.release]
trim-paths = "object"            # no local paths in shipped binaries (1.101)
```

```toml
# .cargo/config.toml
[build]
warnings = "deny"                # CI: deny warnings without RUSTFLAGS=-Dwarnings (1.97)

[registry]
global-min-publish-age = "3 days"  # supply-chain cooldown for new releases (1.100)
```

Notes:
- `cargo install` now uses the packaged lockfile by default (1.100); `--locked` is a no-op.
- A workspace member on edition 2024 can turn off inherited defaults: `{ workspace = true, default-features = false }` (1.99).
- `rust-version` below 1.101: no `split_once` on slices, `try_remove`, `SyncView`, `#[optimize]`; below 1.100: no `!` in type position (use `Infallible`), no `DropGuard`,
  no allocator API; below 1.95 no `if let` guards / `cfg_select!`; below 1.88 no let chains.
