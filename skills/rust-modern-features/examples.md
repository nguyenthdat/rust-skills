# Modern Rust: Compiled Examples

Checked with Rust 1.101 by `tests/validation/check-examples.py`.

## 1.101

```rust
use std::cell::Cell;
use std::fmt;
use std::sync::SyncView;

/// `split_once` on slices: no manual `position` plus two index ranges.
pub fn header(line: &[u8]) -> Option<(&[u8], &[u8])> {
    line.split_once(|b| *b == b':')
}

/// `try_remove` returns `None` where `remove` panics.
pub fn take_job(jobs: &mut Vec<u32>, index: usize) -> Option<u32> {
    jobs.try_remove(index)
}

/// `into_chars` owns the `String`, so the iterator can be returned.
pub fn letters(s: String) -> impl Iterator<Item = char> {
    s.into_chars().filter(|c| c.is_alphabetic())
}

/// `field_with` formats one field without a wrapper type.
pub struct Token(pub String);

impl fmt::Debug for Token {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.debug_struct("Token")
            .field_with("secret", |f| write!(f, "<{} bytes>", self.0.len()))
            .finish()
    }
}

/// `SyncView` makes a `!Sync` value `Sync` by allowing only `&mut` access.
pub fn bump(view: &mut SyncView<Cell<u32>>) {
    view.as_mut().update(|n| n + 1);
}

/// A hint for optimized builds: keep a cold path small.
#[optimize(size)]
pub fn usage() -> &'static str {
    "usage: tool <file>"
}
```

## Never type, let chains, `if let` guards

```rust
use std::str::FromStr;

pub struct Name(pub String);

impl FromStr for Name {
    type Err = !;

    fn from_str(s: &str) -> Result<Self, !> {
        Ok(Self(s.to_owned()))
    }
}

pub fn name(s: &str) -> Name {
    let Ok(name) = s.parse();
    name
}

pub fn port(arg: Option<&str>) -> u16 {
    if let Some(s) = arg
        && let Ok(n) = s.parse()
        && n >= 1024
    {
        n
    } else {
        8080
    }
}

pub fn width(arg: Option<&str>) -> usize {
    match arg {
        Some(s) if let Ok(n) = s.parse() => n,
        Some(_) | None => 80,
    }
}
```

## Cleanup and assertions

```rust
use std::assert_matches;
use std::mem::DropGuard;

pub fn with_cleanup(ok: bool) -> u32 {
    let guard = DropGuard::new(7, |n| println!("undo {n}"));
    if ok {
        return DropGuard::dismiss(guard); // cancels the cleanup and returns the value
    }
    0
}

pub fn check(v: Option<u8>) {
    assert_matches!(v, Some(1..=9), "a digit was parsed earlier");
}
```
