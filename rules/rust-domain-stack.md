---
name: rust-domain-stack
description: "Rust project for a domain with its own skill: browser automation, quant trading, proxy, network, game, data, kernel, cloud, WebAssembly, scripting or parsing."
# TTSR: rust-skills `rust-router, Domain table`.
# Condition: a crate that marks one of these domains, added to Cargo.toml.
condition:
  - '(?m)^[ \t]*(?:chromiumoxide|headless_chrome|fantoccini|thirtyfour|nautilus-[\w-]+|hftbacktest|RustQuant|pingora[\w-]*|hyper|smoltcp|quinn|socket2|hickory-[\w-]+|etherparse|pnet|bevy[\w-]*|rapier[\w-]*|avian[\w-]*|wgpu|datafusion|polars|iceberg|deltalake|parquet|arrow|aya[\w-]*|wdk[\w-]*|kube|bollard|rdkafka|iggy|cedar-policy|casbin|wasm-bindgen|leptos|wasmtime|rhai|rquickjs|monty|ratatui|clap|criterion|winnow|nom|chumsky|logos|lalrpop|pest|tree-sitter|slotmap|petgraph)[ \t]*='
scope:
  - tool:edit(Cargo.toml)
  - tool:write(Cargo.toml)
trigger: manual # Antigravity only; omp uses `condition`
---

# Rust domain crates

Read the skill for the crate you added, if you have not yet:

| Crate | Skill |
|-------|-------|
| `chromiumoxide`, `headless_chrome`, `fantoccini`, `thirtyfour` | `skill://domain-browser` |
| `nautilus-*`, `hftbacktest`, `RustQuant` | `skill://domain-fintech/quant.md` |
| `pingora*` | `skill://domain-proxy` |
| `hyper`, `smoltcp`, `quinn`, `socket2`, `hickory-*`, `etherparse`, `pnet` | `skill://domain-network` |
| `bevy*`, `rapier*`, `avian*`, `wgpu` | `skill://domain-game` |
| `datafusion`, `polars`, `iceberg`, `deltalake`, `parquet`, `arrow` | `skill://domain-data` |
| `aya*`, `wdk*` | `skill://domain-kernel` |
| `kube`, `bollard` | `skill://domain-cloud-native` |
| `rdkafka`, `iggy` | `skill://domain-cloud-native/events.md` |
| `cedar-policy`, `casbin` | `skill://domain-web/access-control.md` |
| `wasm-bindgen`, `leptos`, `wasmtime` | `skill://domain-web/wasm.md` |
| `rhai`, `rquickjs`, `monty` | `skill://design-ecosystem/scripting.md` |
| `ratatui` | `skill://domain-cli/tui.md` |
| `clap` | `skill://domain-cli` (ship shell completion) |
| `criterion` | `skill://design-performance/measure.md` |
| `winnow`, `nom`, `chumsky`, `logos`, `lalrpop`, `pest`, `tree-sitter` | `skill://design-ecosystem/parsers.md` |
| `slotmap`, `petgraph` | `skill://design-patterns/structure.md` |

If the crate was already chosen and is a small part of the task, move on.
