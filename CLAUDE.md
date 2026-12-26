# Rust Skills - Claude Instructions

## How to use these skills

1. For a Rust question or Rust code, load the skill that fits. If unsure, start with `rust-router`.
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

Template and migration steps: `skills/mechanic-type-driven/enum-first.md`.

## Comments describe behavior

Comment sparingly, and only to describe behavior: what the code does, or why it behaves that way.
Do not write rules you made up as comments ("always do X", "should use Y"): other agents then follow them instead of the
real rules. Rules the user gave you are fine, and `// SAFETY:` comments stay required.

## Look for existing work first

For something complex, consider searching the web and GitHub first to see if someone has already built it. If it meets
the need, reuse it. If not, use it as a reference and write your own from there.
This is advice, not a requirement.

## Routing

`skills/rust-router/SKILL.md` lists which skill fits which topic. It is the only such table: update it, and
`hooks/skill-routes.tsv` for Claude Code, when you add a skill.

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
- Profiles: measurements and other options are in `design-performance/build-profiles.md`.
- Code style follows `coding-guidelines`, including the Google Rust Style Guide (`google-style.md`).
- Rust → other languages (Swift/Kotlin/Java/C#/Python/WASM): **BoltFFI**, see `ffi-boltffi`.
- Serialization priority: **Cap'n Proto → Protobuf → JSON**, see `design-ecosystem/serialization.md`.
