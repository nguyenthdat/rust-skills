---
name: rust-build-profiles
description: "Rust Cargo.toml: a new project gets the default dev and release profiles: light debug info for fast builds, one codegen unit for a smaller release binary."
# TTSR: rust-skills `design-performance/build-profiles.md`.
# Conditions: a written manifest with `[package]` or `[workspace]` and no `[profile.*]`, or an edited dev/release profile.
condition:
  - '^(?![\s\S]*\[profile\.)[\s\S]*?(?:^|\n)[ \t]*\[(?:package|workspace)\]'
  - '(?m)^[ \t]*\[profile\.(?:dev|release)\]'
scope:
  - tool:edit(Cargo.toml)
  - tool:write(Cargo.toml)
trigger: manual # Antigravity only; omp uses `condition`
---

# Rust build profiles

```toml
[profile.dev]
debug = "line-tables-only"  # backtraces keep file and line

[profile.dev.package."*"]   # dependencies: compiled once, then reused
opt-level = 1
debug = false

[profile.release]
codegen-units = 1           # smaller binary, slower build
```

The numbers and the options that were tried are in `skill://design-performance/build-profiles.md`.

Profiles count only in the workspace root. If this is a member crate, or the project already chose its profiles, move on.
