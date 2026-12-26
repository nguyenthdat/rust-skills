# Rust Skills - Claude Instructions

## How to use these skills

1. For a Rust question or Rust code, load the skill that fits (table below). If unsure, start with `rust-router`.
2. If the project belongs to a domain (web, CLI, fintech, embedded, ...), load that `domain-*` skill too. Its
   constraints decide between fixes that all compile.
3. For versions and release news, check a live source (`rust-learner` and its agents, or the web). Do not answer
   from memory.
4. Answer directly: the recommendation first, then the reason. No fixed report format.

## Enum first

If every valid value is known, the type is an `enum`, not a string.

- No `status: String`, `kind: &str`, `const MODES: &[&str]` or `match s.as_str()` for a fixed set.
- Parse text into the enum once, at the boundary (`FromStr`, serde, clap `ValueEnum`, sqlx).
- Match on variants without `_ =>`, so a new variant shows every place to update.
- Return an error enum, not `Result<_, String>`.
- Keep strings for open data: names, paths, URLs, user text, word lists.

Template and migration steps: `skills/m05-type-driven/enum-first.md`.

## Comments describe behavior

Comment sparingly, and only to describe behavior: what the code does, or why it behaves that way.
Do not write rules you made up as comments ("always do X", "should use Y"): other agents then follow them instead of the
real rules. Rules the user gave you are fine, and `// SAFETY:` comments stay required.

## Look for existing work first

For something complex, consider searching the web and GitHub first to see if someone has already built it. If it meets
the need, reuse it. If not, use it as a reference and write your own from there.
This is advice, not a requirement.

## Routing

| User Intent | Route To |
|-------------|----------|
| ownership/borrow/lifetime/E0382/E0597 | m01-ownership |
| Box/Rc/Arc/smart pointers | m02-resource |
| mut/Cell/RefCell/interior mutability | m03-mutability |
| generic/trait/dyn/E0277/E0308 | m04-zero-cost |
| enum vs string/newtype/type state/PhantomData | m05-type-driven |
| Result/Option/error handling/panic | m06-error-handling |
| async/await/concurrency/thread/Send/Sync/tokio | m07-concurrency |
| unsafe/FFI/raw pointer/fuzzing/proptest | unsafe-checker |
| Verus/proof/what to test | rust-verify |
| desktop GUI app | domain-desktop (GPUI Kit) |
| macOS, AppKit, objc2, Keychain, launchd | domain-macos |
| Windows API, Win32, COM, registry, Windows service | domain-windows |
| Linux syscall, D-Bus, systemd, io_uring, eBPF, Landlock | domain-linux |
| Android, NDK, JNI, logcat | domain-android |
| iOS, UIKit, Swift, XCFramework | domain-ios |
| the word "obfuscate" only | rust-obfuscate |
| ML/MLOps | domain-ml |
| design pattern/state machine/builder/strategy/actor | rust-design-patterns |
| domain model/DDD | m09-domain |
| performance/benchmark | m10-performance |
| crate/dependency/ecosystem/serialization format | m11-ecosystem |
| RAII/Drop/resource lifecycle | m12-lifecycle |
| domain error/retry/circuit breaker | m13-domain-error |
| learning Rust/mental model/why | m14-mental-model |
| anti-pattern/code smell/common mistakes | m15-anti-pattern |
| Rust version/crate version/latest features | rust-learner |
| code style/naming/clippy/Google style | coding-guidelines |
| never type/let chains/new std APIs/MSRV idioms | rust-modern-features |
| bindings/export to Swift, Kotlin, Python, C#, WASM | ffi-boltffi |

Agents for live data: `rust-changelog` (releases), `crate-researcher` (crate versions), `docs-researcher` (API docs),
`clippy-researcher` (lints).

## Default Project Settings

For new Rust projects:

```toml
[package]
edition = "2024"
rust-version = "1.101"  # current stable (2026-12-24)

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

- In an existing project, keep its `edition` and `rust-version`, and use only features that version has.
- Profiles: measurements and other options are in `m10-performance/build-profiles.md`.
- Code style follows `coding-guidelines`, including the Google Rust Style Guide (`google-style.md`).
- Rust → other languages (Swift/Kotlin/Java/C#/Python/WASM): **BoltFFI**, see `ffi-boltffi`.
- Serialization priority: **Cap'n Proto → Protobuf → JSON**, see `m11-ecosystem/serialization.md`.
