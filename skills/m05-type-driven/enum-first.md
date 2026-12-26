# Enum First: Closed Sets Are Enums, Not Strings

> Read this before writing a field, parameter, constant or `match` that uses string literals for a choice.

## Rule

**If you can list every valid value while writing the code, it is an `enum`.** A string is for text whose values
the program does not know in advance. Parse text into the enum once, where it enters the program (CLI, HTTP, DB,
file); pass the enum everywhere else; turn it back into text only where it leaves.

An enum gives you what a string cannot: a typo is a compile error, a new variant makes the compiler list every
`match` to update, the values are visible in the type, and it is `Copy` with no allocation.

## Which type?

| The values are | Use |
|----------------|-----|
| A fixed set you control (status, kind, mode, level, role, phase) | `enum` |
| A fixed set where each case carries different data | `enum` with fields: `Job::Failed { reason: FailReason }` |
| A mostly known set controlled by someone else (vendor API) | `enum` plus `Other(String)`, or `#[serde(other)] Unknown` if the text can be dropped |
| Two options as a parameter, unclear at the call site | two-variant `enum`, not `bool` |
| Several independent on/off flags stored together | `bitflags`, or a struct of `bool`s |
| Any text with a rule (email, slug, id) | newtype with a checked constructor |
| Values added at run time by users or plugins | `String` or an id newtype |
| Free text (names, messages, host names, paths) | `String` / `&str` |

**Keep strings** for open data: a list of directories to skip, HTTP header names, domains, keywords, SQL. A
`const SKIP_DIRS: &[&str]` that is only compared against outside text is correct. Do not wrap it in an enum.

## Replace these

| Stringly code | Enum code |
|---------------|-----------|
| `status: String`, `kind: &'static str` | `status: Status`, `kind: Kind` |
| `const LEVELS: &[&str] = &["low", "high"]` | `enum Level { Low, High }` with `Level::ALL` |
| Two arrays kept in step: `LABELS[i]` / `VALUES[i]` | one enum with `label(self)` and `as_str(self)` |
| `const MODES: [(&str, &str); 3]` lookup table | one enum with a method per column |
| `if LEVELS.contains(&s)` as validation | `let level: Level = s.parse()?;` |
| `match s.as_str() { "low" => .., _ => .. }` deep in the code | parse at the edge, then `match level { Level::Low => .., Level::High => .. }` |
| `if job.status == "done"` | `if job.status == Status::Done` |
| `matches!(s, "queued" \| "running")` | `status.is_active()` that matches on the enum |
| `is_running: bool, is_done: bool, error: Option<String>` | `enum State { Running, Done, Failed(JobError) }` |
| `Result<T, String>` | `Result<T, MyError>` with one variant per failure the caller can tell apart |
| `HashMap<String, T>` keyed by a fixed set | a struct with one field per key, or `HashMap<Kind, T>` |
| Index constants `const TAB_HISTORY: usize = 0` | `enum Tab { History, .. }` |

## Template (std only)

```rust
use std::fmt;
use std::str::FromStr;

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub enum Severity {
    Low,
    Medium,
    High,
}

impl Severity {
    pub const ALL: [Self; 3] = [Self::Low, Self::Medium, Self::High];

    /// Stable text form used on the wire and in the database.
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Low => "low",
            Self::Medium => "medium",
            Self::High => "high",
        }
    }
}

impl fmt::Display for Severity {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.pad(self.as_str())
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ParseSeverityError(String);

impl fmt::Display for ParseSeverityError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "unknown severity {:?}, expected one of: ", self.0)?;
        for (i, s) in Severity::ALL.into_iter().enumerate() {
            let sep = if i == 0 { "" } else { ", " };
            write!(f, "{sep}{s}")?;
        }
        Ok(())
    }
}

impl std::error::Error for ParseSeverityError {}

impl FromStr for Severity {
    type Err = ParseSeverityError;

    fn from_str(s: &str) -> Result<Self, Self::Err> {
        Self::ALL
            .into_iter()
            .find(|v| v.as_str() == s)
            .ok_or_else(|| ParseSeverityError(s.to_owned()))
    }
}
```

- The strings live in `as_str` only. `FromStr`, `Display` and the error message reuse it, so they cannot disagree.
- `PartialOrd`/`Ord` follow declaration order, so `severity >= Severity::Medium` replaces a string-to-number ranking.
- The compiler checks `as_str` but not `ALL`: a new variant can be missing from the list. With many variants, or
  if the crate already uses `strum`, derive the list (`strum::VariantArray`) instead of writing it.

## With derives the project already uses

Do not add a crate for one enum. If it is already there:

```rust,crates
use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize, clap::ValueEnum)]
#[serde(rename_all = "snake_case")]
#[value(rename_all = "snake_case")]
pub enum Redirects {
    Never,
    OnSite,
    InScope,
    Always,
}

/// A vendor's field: known values are typed, a new one does not break parsing.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Provider {
    Github,
    Gitlab,
    #[serde(untagged)]
    Other(String),
}

/// Cases with different data. Impossible combinations cannot be built.
#[derive(Debug, Serialize, Deserialize)]
#[serde(tag = "status", rename_all = "snake_case")]
pub enum Job {
    Queued,
    Running { started_at: u64 },
    Failed { code: i32 },
}
```

| Crate | Gives you |
|-------|-----------|
| `serde` | `rename_all`, `tag`, `other`, `untagged` last variant as fallback |
| `clap` | `ValueEnum`: parsing, `--help` list and shell completion |
| `strum` | `Display`, `EnumString`, `IntoStaticStr`, `VariantArray`, `EnumIter` |
| `sqlx` | `#[derive(sqlx::Type)]` with `rename_all` for text or native enum columns |

## Matching

- On your own enum, **list the variants; do not write `_ =>`**. The wildcard switches off the check you wanted.
  Clippy: `wildcard_enum_match_arm` (restriction), `match_wildcard_for_single_variants` (pedantic).
- Put a question asked in more than one place in a method (`is_active()`, `label()`), not in repeated `matches!`.
- `#[non_exhaustive]` only on enums published to other teams or crates.io. Inside a workspace it forces `_ =>`
  on every other crate and hides missing arms.
- If one variant is much larger than the rest, box its payload (clippy `large_enum_variant`).

## Changing existing string code

1. Collect the values really used: literals in code, the DB column, saved files, API samples.
2. Write the enum with **exactly those strings** in `as_str` or `rename`, so stored data keeps working.
3. Change the field or parameter type and let the compiler lead you to each use.
4. Parse at each entry point. Decide there what an unknown value does: error, `Other(String)`, or a default
   chosen on purpose and logged.
5. Test the round trip: for every variant, `v.as_str().parse() == Ok(v)`, plus one unknown value.

Do not mix this into an unrelated fix. If the strings cross a public API or a stored format, change the Rust type
and keep the text the same.
