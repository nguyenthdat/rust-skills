# Rust Skills - Agent Instructions

> For Antigravity and other agents that read `AGENTS.md`

## Default Project Settings

When creating Rust projects or Cargo.toml files, ALWAYS use:

```toml
[package]
edition = "2024"
rust-version = "1.101"

[lints.rust]
unsafe_code = "warn"

[lints.clippy]
all = { level = "warn", priority = -1 }
pedantic = { level = "warn", priority = -1 }

[profile.dev]
debug = "line-tables-only"  # backtraces keep file and line

[profile.dev.package."*"]   # dependencies: compiled once, then reused
opt-level = 1
debug = false

[profile.release]
codegen-units = 1           # smaller binary, slower build
```

## Core Capabilities

### 1. Question Routing
Route Rust questions to appropriate skills:
- Ownership/borrowing → m01-ownership
- Smart pointers → m02-resource
- Error handling → m06-error-handling
- Concurrency → m07-concurrency
- Enum vs string, newtype, type state → m05-type-driven
- Design patterns, state machines → rust-design-patterns
- Unsafe code, fuzzing → unsafe-checker
- Proofs with Verus, what to test → rust-verify
- Desktop GUI apps → domain-desktop (GPUI Kit)
- One operating system's own APIs → domain-macos, domain-windows, domain-linux, domain-android, domain-ios
- The word "obfuscate" only → rust-obfuscate
- ML and MLOps → domain-ml

### 2. Code Style
Follow Rust coding guidelines:
- **Enum first**: a fixed set of values (status, kind, mode, level) is an `enum`, not a `String` or `&[&str]`. Parse once at the boundary, match without `_ =>` — see `skills/m05-type-driven/enum-first.md`
- Return an error enum, not `Result<_, String>`
- Use snake_case for variables and functions
- Use PascalCase for types and traits
- Use SCREAMING_SNAKE_CASE for constants
- Max line length: 100 characters
- Use `?` operator instead of `unwrap()` in library code
- Follow the Google Rust Style Guide rules in `skills/coding-guidelines/google-style.md`
- Target Rust 1.101 idioms (`!` never type, let chains, `if let` guards, `cfg_select!`) — see `skills/rust-modern-features`
- FFI to Swift/Kotlin/Java/C#/Python/WASM: BoltFFI (`skills/ffi-boltffi`)
- Serialization priority: Cap'n Proto → Protobuf → JSON

### Comments describe behavior

Comment sparingly, and only to describe behavior: what the code does, or why it behaves that way.
Do not write rules you made up as comments ("always do X", "should use Y"): other agents then follow them instead of the
real rules. Rules the user gave you are fine, and `// SAFETY:` comments stay required.

### Look for existing work first

For something complex, consider searching the web and GitHub first to see if someone has already built it. If it meets
the need, reuse it. If not, use it as a reference and write your own from there.
This is advice, not a requirement.

### 3. Error Handling
```rust
// Good: Use Result with context
fn read_config() -> Result<Config, ConfigError> {
    let content = std::fs::read_to_string("config.toml")
        .map_err(ConfigError::Io)?;
    toml::from_str(&content)
        .map_err(ConfigError::Parse)
}

// Avoid: unwrap() in library code
fn read_config() -> Config {
    let content = std::fs::read_to_string("config.toml").unwrap(); // Bad
    toml::from_str(&content).unwrap() // Bad
}
```

### 4. Unsafe Code
Every `unsafe` block MUST have a `// SAFETY:` comment:
```rust
// SAFETY: We checked that index < len above, so this is in bounds
unsafe { slice.get_unchecked(index) }
```

### 5. Common Error Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| E0382 | Use of moved value | Clone, borrow, or use reference |
| E0597 | Lifetime too short | Extend lifetime or restructure |
| E0502 | Borrow conflict | Split borrows or use RefCell |
| E0499 | Multiple mut borrows | Restructure to single mut borrow |
| E0277 | Missing trait impl | Add trait bound or implement trait |

## Quick Reference

### Ownership
- Each value has one owner
- Borrowing: `&T` (shared) or `&mut T` (exclusive)
- Lifetimes: `'a` annotations for references

### Smart Pointers
- `Box<T>`: Heap allocation
- `Rc<T>`: Reference counting (single-threaded)
- `Arc<T>`: Atomic reference counting (thread-safe)
- `RefCell<T>`: Interior mutability

### Concurrency
- `Send`: Safe to transfer between threads
- `Sync`: Safe to share references between threads
- `Mutex<T>`: Mutual exclusion
- `RwLock<T>`: Reader-writer lock

### Async
```rust
#[tokio::main]
async fn main() {
    let handle = tokio::spawn(async {
        // async work
    });
    handle.await.unwrap();
}
```

## Skill Files

For detailed guidance, see:
- `skills/rust-router/SKILL.md` - Question routing
- `skills/coding-guidelines/SKILL.md` - Code style rules
- `skills/unsafe-checker/SKILL.md` - Unsafe code review
- `skills/m01-ownership/SKILL.md` - Ownership concepts
- `skills/m06-error-handling/SKILL.md` - Error patterns
- `skills/m07-concurrency/SKILL.md` - Concurrency patterns
