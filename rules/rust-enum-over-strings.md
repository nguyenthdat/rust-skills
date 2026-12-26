---
name: rust-enum-over-strings
description: "Rust: a closed set of values (status, kind, mode, level, role) is an `enum`, not `String`/`&str` fields, `&[&str]` lists, string `match` arms or string comparisons."
# TTSR: rust-skills `mechanic-type-driven/enum-first.md`.
# Conditions: a choice-like name typed as text; a `match` on `.as_str()` whose
# first arm is a literal; a choice-like field compared with a literal;
# `matches!` over string alternatives; `["a", "b"].contains(..)`; a constant
# list or label/value table with a choice-like name; `Result<_, String>` as a
# return type. Lists of open data (`SKIP_DIRS`, header names) stay quiet.
condition:
  - '\b(?:kind|status|state|mode|level|severity|phase|role|category|priority|direction|\w+_(?:kind|status|state|mode|level|severity|phase|role|category|priority|direction))[ \t]*:[ \t]*(?:Option[ \t]*<[ \t]*)?(?:String\b|&(?:''\w+[ \t]+)?str\b)(?!::)'
  - '\bmatch\b[^{};\n]*\.(?:as_str|as_deref|to_lowercase|to_uppercase|to_ascii_lowercase|to_ascii_uppercase)\(\)[ \t]*\{\s*(?:Some\([ \t]*)?"'
  - '\.(?:kind|status|state|mode|level|severity|phase|role|category|priority|direction)(?:\.as_str\(\)|\.as_deref\(\))?[ \t]*[!=]=[ \t]*(?:Some\([ \t]*)?"'
  - '\bmatches!\([^;"]*,\s*(?:Some\([ \t]*)?"[^"\n]*"\s*\|\s*"'
  - '\[\s*"[^"\n]*"(?:\s*,\s*"[^"\n]*")+\s*,?\s*\]\s*\.contains\('
  - '\b(?:const|static)[ \t]+(?:\w+_)?(?:KIND|STATUS|STATUSE|STATE|MODE|LEVEL|SEVERITY|SEVERITIE|PHASE|ROLE|CATEGORY|CATEGORIE|PRIORITY|PRIORITIE|DIRECTION|LABEL|CHOICE|VARIANT|VALUE)S?[ \t]*:[ \t]*&?(?:''static[ \t]+)?\[[ \t]*\(?[ \t]*&(?:''static[ \t]+)?str\b'
  - '->[ \t]*(?:[\w:]*::)?Result[ \t]*<[^;{}\n]*,[ \t]*(?:String|&''static[ \t]+str)[ \t]*>'
scope:
  - tool:edit(*.rs)
  - tool:write(*.rs)
trigger: manual # Antigravity only; omp uses `condition`
---

# Rust: closed sets are enums, not strings

**If you can list every valid value while writing the code, it is an `enum`.** A typo then fails to compile, and a new variant makes the compiler show every `match` to update.

| Instead of | Write |
|---|---|
| `status: String`, `kind: &str` | `status: Status`, `kind: Kind` |
| `const LEVELS: &[&str]` used as the valid values | `enum Level` with `Level::ALL` |
| Parallel arrays or `(&str, &str)` tables of labels and values | one enum with `label()` and `as_str()` |
| `match s.as_str() { "low" => … }` inside the logic | `let level: Level = s.parse()?;` at the edge, then `match level` |
| `x.status == "done"`, `matches!(s, "a" \| "b")` | `x.status == Status::Done`, or a method such as `is_active()` |
| `Result<T, String>` | `Result<T, MyError>` with a variant per failure |

- **Parse once at the boundary** (CLI, HTTP, DB, file) with `FromStr`, serde `rename_all` or clap `ValueEnum`. Write text only in `as_str()`/`Display`.
- **Keep the stored text identical** when you convert existing code, and test that every variant round-trips.
- **For a set someone else controls**, add `Other(String)` or `#[serde(other)] Unknown`.
- **List your own variants in `match`**; `_ =>` turns off the missing-case check.

If the rust-skills catalog is available, `mechanic-type-driven/enum-first.md` has the full template.

Strings are right for open data: free text, names, hosts, paths, header names, keyword and skip lists, values that users or plugins define, and the one `FromStr`/`as_str` that converts the enum. If this is one of those, or a signature you do not control, move on.
