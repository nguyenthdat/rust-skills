---
name: rust-workspace-dependencies
description: "Rust workspaces: declare every dependency (crates.io, git, and internal path crates) once in root [workspace.dependencies]; member crates use `name.workspace = true`."
# TTSR: fires when a Cargo.toml dependency line pins a version, git source or
# path inline instead of inheriting from [workspace.dependencies].
# The root manifest's own [workspace.dependencies] lines also match; the body
# tells the agent to move on in that case.
condition:
  - '(?m)^[ \t]*(?!(?:name|version|edition|rust-version|license|license-file|description|authors|repository|homepage|documentation|readme|resolver|build|links|publish|default-run|path|crate-type|harness|members|exclude|include|inherits|opt-level|debug|lto|panic|strip|codegen-units|channel|profile|target|rustflags|runner)[ \t]*=)[A-Za-z0-9_-]+[ \t]*=[ \t]*"[^"]*"[ \t]*$'
  - '(?m)^[ \t]*[A-Za-z0-9_-]+[ \t]*=[ \t]*\{[^}\n]*\b(?:version|path|git)[ \t]*='
scope:
  - tool:edit(Cargo.toml)
  - tool:write(Cargo.toml)
trigger: manual # Antigravity only; omp uses `condition`
---

# Rust dependencies live in `[workspace.dependencies]`

In a Cargo workspace, declare every dependency once in the root `Cargo.toml`, including internal path crates:

```toml
# <root>/Cargo.toml
[workspace]
members = ["crates/*"]
resolver = "3"

[workspace.dependencies]
# internal crates: path + version, declared here too
my-core = { path = "crates/my-core", version = "0.1.0" }
my-proto = { path = "crates/my-proto", version = "0.1.0" }
# external crates
tokio = { version = "1", default-features = false }
serde = { version = "1", features = ["derive"] }
```

Member crates only inherit:

```toml
# crates/my-app/Cargo.toml
[dependencies]
my-core.workspace = true
tokio = { workspace = true, features = ["rt-multi-thread", "macros"] }

[dev-dependencies]
my-proto.workspace = true
```

- Never write `version = …`, `path = "../…"` or `git = …` in a member crate; add or bump it in the root and inherit.
- On top of `workspace = true`, members may add `features` and `optional = true`. Since 1.99, a member on edition 2024 can also set `default-features = false`; on older toolchains or editions it is ignored, so put it in the root entry.
- Also inherit package metadata: `edition.workspace = true`, `rust-version.workspace = true`, `license.workspace = true`, and `[lints] workspace = true`.

If this edit is the root `[workspace.dependencies]` table itself, or the project is a single crate with no `[workspace]`, move on.
