---
name: rust-tracing
description: "Rust diagnostics go through `tracing`, not `println!`, `dbg!` or `log`."
# TTSR: rust-skills `design-ecosystem/observability.md`.
# Condition: a print macro in Rust source, or a `log` family crate in Cargo.toml.
condition:
  - '\b(?:println|eprintln|dbg)!\('
  - '(?m)^[ \t]*(?:log|env_logger|pretty_env_logger|simple_logger|fern|log4rs|slog)[ \t]*='
scope:
  - tool:edit(*.rs)
  - tool:write(*.rs)
  - tool:edit(Cargo.toml)
  - tool:write(Cargo.toml)
trigger: manual # Antigravity only; omp uses `condition`
---

# Rust diagnostics: tracing

Diagnostics use `tracing` events and spans with fields. Read `skill://design-ecosystem/observability.md` if you have not yet.

Output that the user of a CLI asked for, build scripts (`cargo::` lines), tests and examples may print. In those cases, move on.
