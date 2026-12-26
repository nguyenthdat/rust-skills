---
name: rust-router
description: |-
  Read this FIRST for every Rust question or change, before you answer, even when the question is short or you already
  know the answer: it holds fixed choices of crates and rules, which differ from the usual ones. It is the only
  Rust skill in the list; the others are hidden and only this one says which to read. Covers compile errors (E0382, E0277),
  ownership, async, error handling, design, performance, benchmarks, unsafe, proofs, crate choice, databases, parsers, logging, CLI,
  TUI, web, cloud, network, macOS, Windows, Linux, Android, iOS, cryptography, data, ML, games, kernel, embedded,
  "obfuscate" and "hardcore".
  Triggers: Rust, cargo, rustc, crate, Cargo.toml, .rs, 所有权, 借用, 生命周期, 编译错误, 异步, 并发
globs: ["**/Cargo.toml", "**/*.rs"]
---

# Rust Router

> **Version:** 2.9.0 | **Last Updated:** 2026-12-26 | **Rust baseline:** 1.101 stable

Find the rows that match, **read those skills before you answer**, and only those. Every skill below is manual.

| Agent | How to read a skill |
|-------|---------------------|
| Claude Code | Already in context if the prompt hook matched it. Otherwise read `${CLAUDE_SKILL_DIR}/../<skill>/SKILL.md` |
| omp | Read `skill://<skill>` or `skill://<skill>/<file.md>` |
| Antigravity | Read `../<skill>/SKILL.md`, next to this folder |

- An error inside a known domain needs two skills: the one for the error and the one for the domain. The error often
  comes from a design that does not fit the domain, so fix the design and not only the message.
- For something complex, consider searching the web and GitHub first. If existing work meets the need, reuse it. If not,
  use it as a reference and write your own. This is advice, not a requirement.
- If every valid value is known, write an `enum` and parse once at the boundary, not `status: String` or `&[&str]`.
- Diagnostics go through `tracing`, not `println!`.
- New project or new `Cargo.toml`: use `new-project.md` in this folder.

## Language (Layer 1)

| Pattern | Skill |
|---------|-------|
| move, borrow, lifetime: E0382, E0597, E0505, E0506, E0507, E0515, E0716, E0106 | `mechanic-ownership` |
| Box, Rc, Arc, Weak, RefCell, Cell | `mechanic-resource` |
| `mut`, interior mutability: E0596, E0499, E0502 | `mechanic-mutability` |
| generics, traits, dispatch: E0277, E0308, E0599, E0038 | `mechanic-zero-cost` |
| newtype, typestate, PhantomData; status, kind or mode held in a string | `mechanic-type-driven` (`enum-first.md`) |
| Result, `?`, panic, anyhow, thiserror | `mechanic-error-handling` |
| Send, Sync, thread, async, channel, deadlock, E0277 on `Send` | `mechanic-concurrency` |
| `select!`, `timeout`, cancellation, `JoinSet`, errors in async code | `mechanic-concurrency` (`async.md`) |
| unsafe, raw pointer, transmute, hand-written `extern`; fuzzing, proptest | `unsafe-checker` (`fuzzing-and-audit.md`) |
| features up to 1.101, MSRV, never type | `rust-modern-features` |
| style, naming, clippy | `coding-guidelines` |

## Design (Layer 2)

| Pattern | Skill |
|---------|-------|
| design pattern, state machine, builder, strategy, actor, code structure | `design-patterns` |
| graceful shutdown, arena or index, graph, ports and adapters | `design-patterns` (`structure.md`) |
| domain model, entity, value object, aggregate | `design-domain` |
| slow code, allocation, cache | `design-performance` |
| benchmark, criterion, flamegraph, profiling | `design-performance` (`measure.md`) |
| slow build, `[profile.*]` | `design-performance` (`build-profiles.md`) |
| which crate, features, workspace, E0433 | `design-ecosystem` |
| database, SQL, sqlx | `design-ecosystem` (`database.md`) |
| serialization, Cap'n Proto, Protobuf, JSON | `design-ecosystem` (`serialization.md`) |
| parser, lexer, grammar, own language or format | `design-ecosystem` (`parsers.md`) |
| logging, tracing, OpenTelemetry | `design-ecosystem` (`observability.md`) |
| scripts inside the app: Rhai, JavaScript, Python | `design-ecosystem` (`scripting.md`) |
| RAII, Drop, pool, lazy init | `design-lifecycle` |
| retry, circuit breaker, error categories | `design-domain-error` |
| proof, Verus, Lean, what to test, critical logic | `design-verify` |
| how to think about Rust, learning | `design-mental-model` |
| code smell, pitfall, review | `design-anti-pattern` |

## Domain (Layer 3)

| Pattern | Skill |
|---------|-------|
| web service, HTTP, REST, axum, HTTP client, browser fingerprint | `domain-web` |
| roles, permissions, RBAC, ABAC | `domain-web` (`access-control.md`) |
| WebAssembly, Leptos, wasm-bindgen | `domain-web` (`wasm.md`) |
| browser automation, headless Chrome, DevTools, scraping rendered pages | `domain-browser` |
| reverse proxy, load balancer, web server like Nginx | `domain-proxy` |
| sockets, TCP, UDP, QUIC, DNS, packets, own protocol | `domain-network` |
| Kubernetes, Docker, gRPC, microservice | `domain-cloud-native` |
| events, Kafka, Redpanda, Iggy, outbox | `domain-cloud-native` (`events.md`) |
| service mesh | `domain-cloud-native` (`service-mesh.md`) |
| encryption, signature, password, key, post-quantum | `domain-crypto` |
| data warehouse, ETL, pipeline, Parquet, Iceberg, DataFusion, Polars | `domain-data` |
| ML model, inference, training | `domain-ml` (`development.md`, `mlops.md`) |
| game, Bevy, ECS, physics | `domain-game` |
| CLI, clap, shell completion | `domain-cli` |
| TUI, ratatui | `domain-cli` (`tui.md`) |
| desktop app, GUI, GPUI | `domain-desktop` |
| macOS / Windows / Linux APIs | `domain-macos` / `domain-windows` / `domain-linux` |
| Android / iOS | `domain-android` / `domain-ios` |
| kernel module, driver, eBPF | `domain-kernel` |
| `no_std`, microcontroller, firmware / IoT, MQTT | `domain-embedded` / `domain-iot` |
| money, payment, ledger | `domain-fintech` |
| quant, strategy, backtest, market data, order execution | `domain-fintech` (`quant.md`) |
| Rust library for Swift, Kotlin, Java, C#, Python or JavaScript | `ffi-boltffi` |

## Tools

| Pattern | Skill |
|---------|-------|
| newest version, newest docs of a crate, release notes | `rust-learner` |
| definitions and references / callers / implementors | `rust-code-navigator` / `rust-call-graph` / `rust-trait-explorer` |
| symbols and structure / rename, extract / dependency tree | `rust-symbol-analyzer` / `rust-refactor-helper` / `rust-deps-visualizer` |
| security or full audit with external tools | `/audit`, see `integrations/os-checker.md` |

## Only When the User Says So

| The user says | Skill |
|---------------|-------|
| "obfuscate", "làm rối code" | `rust-obfuscate` |
| "hardcore", or names the machine, CPU or GPU to tune for | `rust-hardcore` (omp only) |

Do not load these two for a plain release build or a plain performance question.
