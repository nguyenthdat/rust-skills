# Build Profiles

Default for a new project, in the workspace root `Cargo.toml`:

```toml
[profile.dev]
debug = "line-tables-only"  # backtraces keep file and line

[profile.dev.package."*"]   # dependencies: compiled once, then reused
opt-level = 1
debug = false

[profile.release]
codegen-units = 1           # smaller binary, slower build
```

- `cargo build`, `cargo run` and `cargo test` use `dev`. `cargo build --release` uses `release`.
- `line-tables-only` hides variables in a debugger. For a debugger session: `cargo build --config 'profile.dev.debug=true'`.
- Generic code from a dependency is compiled in your crate, so it stays at your crate's `opt-level`.
- `[profile.*]` in `~/.cargo/config.toml` overrides the same keys in `Cargo.toml`. Check it when a profile seems to have no effect.
- `panic = "abort"` is not in the default: it disables `catch_unwind`, which web servers and task runtimes use to survive a panic.

## Measurements

Rust 1.100.1, i9-11900, Linux x86-64. "Edit" is a rebuild after one change in the main crate.
"Web" is a small axum + serde server. Speed is a regex search with ripgrep over the same file.

| `dev` | Web clean / edit | ripgrep clean / edit | ripgrep `target` | ripgrep speed |
|-------|------------------|----------------------|------------------|---------------|
| Cargo default | 10.8 s / 1.51 s | 5.0 s / 0.30 s | 459 MB | 4594 ms |
| `line-tables-only` | 10.1 s / 1.33 s | 4.5 s / 0.30 s | 317 MB | 4331 ms |
| + dependencies `debug = false` | 9.9 s / 1.33 s | 4.4 s / 0.28 s | 243 MB | 4279 ms |
| **+ dependencies `opt-level = 1`** | 15.0 s / 1.25 s | 5.9 s / 0.27 s | 234 MB | 578 ms |
| + dependencies `opt-level = 3` | 18.0 s / 1.24 s | 6.5 s / 0.26 s | 240 MB | 494 ms |

If clean builds matter more than run speed (for example CI without a cache), drop `opt-level = 1`.
`[profile.dev.build-override] opt-level = 3`, which optimizes proc macros, made the clean web build 4.7 s slower and saved 0.06 s per edit.

| `release` | Web clean / edit | Web binary | ripgrep clean / edit | ripgrep binary | ripgrep speed |
|-----------|------------------|------------|----------------------|----------------|---------------|
| Cargo default | 18.9 s / 8.2 s | 5.3 MB | 7.7 s / 2.1 s | 6.2 MB | 228 ms |
| `lto = "thin"` | 16.7 s / 9.1 s | 5.2 MB | 9.0 s / 4.8 s | 6.4 MB | 230 ms |
| **`codegen-units = 1`** | 37.0 s / 27.7 s | 3.8 MB | 16.7 s / 8.4 s | 5.0 MB | 227 ms |
| thin + `codegen-units = 1` | 40.1 s / 31.7 s | 3.8 MB | 17.2 s / 11.2 s | 5.2 MB | 231 ms |
| `lto = "fat"` + `codegen-units = 1` | 43.1 s / 35.0 s | 3.5 MB | 26.3 s / 20.3 s | 4.7 MB | 226 ms |

No release setting changed ripgrep's speed. A program whose hot path crosses crates may gain from LTO: benchmark it before adding `lto`.
If you rebuild release often, remove `codegen-units = 1`.
