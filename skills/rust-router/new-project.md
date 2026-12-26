# New Project Settings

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

Profiles belong in the workspace root. Measurements and other options: `design-performance` (`build-profiles.md`).
In an existing project, keep its `edition`, `rust-version` and profiles, and use only features that version has.
