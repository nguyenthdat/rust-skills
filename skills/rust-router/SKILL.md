---
name: rust-router
description: |-
  Read this FIRST for every Rust question or change, even a short one, before you answer from memory. It is the only
  Rust skill in the list: the others are hidden and only this one says which to read. Covers compile errors (E0382, E0277, ...),
  ownership, async, error handling, design patterns, performance, unsafe, crate choice, macOS, Windows, Linux, Android,
  iOS, desktop, web, CLI, ML, embedded, "obfuscate" and "hardcore".
  Triggers: Rust, cargo, rustc, crate, Cargo.toml, .rs, 所有权, 借用, 生命周期, 编译错误, 异步, 并发
globs: ["**/Cargo.toml", "**/*.rs"]
---

# Rust Question Router

> **Version:** 2.7.0 | **Last Updated:** 2026-12-26 | **Rust baseline:** 1.101 stable

## Meta-Cognition Framework

### Core Principle

**Don't answer directly. Trace through the cognitive layers first.**

```
Layer 3: Domain Constraints (WHY)
├── Business rules, regulatory requirements
├── domain-fintech, domain-web, domain-cli, etc.
└── "Why is it designed this way?"

Layer 2: Design Choices (WHAT)
├── Architecture patterns, DDD concepts
├── m09-m15 skills
└── "What pattern should I use?"

Layer 1: Language Mechanics (HOW)
├── Ownership, borrowing, lifetimes, traits
├── m01-m07 skills
└── "How do I implement this in Rust?"
```

### Routing by Entry Point

| User Signal | Entry Layer | Direction | First Skill |
|-------------|-------------|-----------|-------------|
| E0xxx error | Layer 1 | Trace UP ↑ | m01-m07 |
| Compile error | Layer 1 | Trace UP ↑ | Error table below |
| "How to design..." | Layer 2 | Check L3, then DOWN ↓ | m09-domain, rust-design-patterns |
| "Building [domain] app" | Layer 3 | Trace DOWN ↓ | domain-* |
| "Best practice..." | Layer 2 | Both directions | m09-m15 |
| Performance issue | Layer 1 → 2 | UP then DOWN | m10-performance |

### CRITICAL: Dual-Skill Loading

**When domain keywords are present, you MUST load BOTH skills:**

| Domain Keywords | L1 Skill | L3 Skill |
|-----------------|----------|----------|
| Web API, HTTP, axum, handler | m07-concurrency | **domain-web** |
| 交易, 支付, trading, payment | m01-ownership | **domain-fintech** |
| CLI, terminal, clap | m07-concurrency | **domain-cli** |
| kubernetes, grpc, microservice | m07-concurrency | **domain-cloud-native** |
| embedded, no_std, MCU | m02-resource | **domain-embedded** |

---

## INSTRUCTIONS

### Load a Skill

This router is the only skill that loads by itself. Every other skill in the tables below is manual: when a pattern
matches, read its file before you answer, and only the ones that match.

| Agent | How to read it |
|-------|----------------|
| Claude Code | Already in context if the prompt hook matched it. Otherwise read `${CLAUDE_SKILL_DIR}/../<skill>/SKILL.md` |
| omp | Read `skill://<skill>` or `skill://<skill>/<file.md>` |
| Antigravity | Read `../<skill>/SKILL.md`, next to this folder |

### Enum first

Before writing `status: String`, `const X: &[&str]` or `match s.as_str()`: if every valid value is known, write an
`enum` and parse once at the boundary. Template: `../m05-type-driven/enum-first.md`.

### Look for existing work first

For something complex, consider searching the web and GitHub first to see if someone has already built it. If it meets
the need, reuse it. If not, use it as a reference and write your own from there.
This is advice, not a requirement.

### Default Project Settings

When creating new Rust projects or Cargo.toml files, ALWAYS use:

```toml
[package]
edition = "2024"  # ALWAYS use latest stable edition
rust-version = "1.101"  # current stable; idioms → rust-modern-features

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

---

## Layer 1 Skills (Language Mechanics)

| Pattern | Route To |
|---------|----------|
| move, borrow, lifetime, E0382, E0597 | m01-ownership |
| Box, Rc, Arc, RefCell, Cell | m02-resource |
| mut, interior mutability, E0499, E0502, E0596 | m03-mutability |
| generic, trait, inline, monomorphization | m04-zero-cost |
| type state, phantom, newtype | m05-type-driven |
| **fixed set of values: status, kind, mode, level, `match` on strings, `&[&str]` of options** | **m05-type-driven** (`enum-first.md`) |
| Result, Error, panic, ?, anyhow, thiserror | m06-error-handling |
| Send, Sync, thread, async, channel | m07-concurrency |
| unsafe, FFI, extern, raw pointer, transmute | **unsafe-checker** |
| bindings to Swift/Kotlin/Java/C#/Python/WASM, boltffi, mobile SDK | **ffi-boltffi** |

## Only When the User Says So

| The user says | Route To |
|---------------|----------|
| "obfuscate", "làm rối code" | **rust-obfuscate** |
| "hardcore", or names the machine, CPU or GPU to tune for | **rust-hardcore** (omp only) |

Do not load these two for a plain release build or a plain performance question.

## Layer 2 Skills (Design Choices)

| Pattern | Route To |
|---------|----------|
| design pattern, state machine, builder, strategy, actor, how to structure | **rust-design-patterns** |
| Verus, proof, formal verification, what to test | **rust-verify** |
| fuzzing, cargo-fuzz, proptest, unsafe audit | **unsafe-checker** (`fuzzing-and-audit.md`) |
| domain model, business logic | m09-domain |
| performance, optimization, benchmark | m10-performance |
| integration, interop, crate choice | m11-ecosystem |
| serialization format, capnp, protobuf, JSON | m11-ecosystem (`serialization.md`) |
| resource lifecycle, RAII, Drop | m12-lifecycle |
| domain error, recovery strategy | m13-domain-error |
| mental model, how to think | m14-mental-model |
| anti-pattern, common mistake, pitfall | m15-anti-pattern |

## Layer 3 Skills (Domain Constraints)

| Domain Keywords | Route To |
|-----------------|----------|
| fintech, trading, decimal, currency | domain-fintech |
| ml, tensor, model, inference, MLOps | domain-ml |
| desktop app, GUI, GPUI | domain-desktop |
| macOS, AppKit, objc2, Keychain, launchd | domain-macos |
| Windows API, Win32, COM, registry, Windows service | domain-windows |
| Linux syscall, D-Bus, systemd, io_uring, eBPF, Landlock | domain-linux |
| Android, NDK, JNI, logcat | domain-android |
| iOS, UIKit, Swift, XCFramework | domain-ios |
| kubernetes, docker, grpc, microservice | domain-cloud-native |
| embedded, sensor, mqtt, iot | domain-iot |
| web server, HTTP, REST, axum, actix | domain-web |
| CLI, command line, clap, terminal | domain-cli |
| no_std, microcontroller, firmware | domain-embedded |

---

## Error Code Routing

| Error Code | Route To | Common Cause |
|------------|----------|--------------|
| E0382 | m01-ownership | Use of moved value |
| E0597 | m01-ownership | Lifetime too short |
| E0506 | m01-ownership | Cannot assign to borrowed |
| E0507 | m01-ownership | Cannot move out of borrowed |
| E0515 | m01-ownership | Return local reference |
| E0716 | m01-ownership | Temporary value dropped |
| E0106 | m01-ownership | Missing lifetime specifier |
| E0596 | m03-mutability | Cannot borrow as mutable |
| E0499 | m03-mutability | Multiple mutable borrows |
| E0502 | m03-mutability | Borrow conflict |
| E0277 | m04/m07 | Trait bound not satisfied |
| E0308 | m04-zero-cost | Type mismatch |
| E0599 | m04-zero-cost | No method found |
| E0038 | m04-zero-cost | Trait not dyn compatible |
| E0433 | m11-ecosystem | Cannot find crate/module |

---

## Functional Routing Table

| Pattern | Route To | Action |
|---------|----------|--------|
| latest version, what's new | **rust-learner** | Use agents |
| never type, `!`, let chains, if-let guard, cfg_select, features ≤ 1.101 | **rust-modern-features** | Read skill |
| API, docs, documentation | **docs-researcher** | Use agent |
| code style, naming, clippy, Google style | **coding-guidelines** | Read skill |
| unsafe code, FFI | **unsafe-checker** | Read skill |
| export Rust to other languages | **ffi-boltffi** | Read skill |
| code review | **os-checker** | See `integrations/os-checker.md` |
| build speed, `[profile.*]` | **m10-performance** (`build-profiles.md`) | Read file |
| symbols and structure / callers / implementors | **rust-symbol-analyzer** / **rust-call-graph** / **rust-trait-explorer** | Read skill |
| definitions and references / rename, extract / dependency tree | **rust-code-navigator** / **rust-refactor-helper** / **rust-deps-visualizer** | Read skill |

---

## Priority Order

1. **Identify cognitive layer** (L1/L2/L3)
2. **Load entry skill** (m0x/m1x/domain)
3. **Trace through layers** (UP or DOWN)
4. **Cross-reference skills** as indicated in "Trace" sections
5. **Answer with reasoning chain**

### Keyword Conflict Resolution

| Keyword | Resolution |
|---------|------------|
| `unsafe` | **unsafe-checker** (more specific than m11) |
| `FFI` / `bindings` | **ffi-boltffi** when exporting Rust → other languages; **unsafe-checker** for hand-written `extern` |
| `error` | **m06** for general, **m13** for domain-specific |
| `RAII` | **m12** for design, **m01** for implementation |
| `crate` | **rust-learner** for version, **m11** for integration |
| `tokio` | **tokio-*** for API, **m07** for concepts |

**Priority Hierarchy:**

```
1. Error codes (E0xxx) → Direct lookup, highest priority
2. Domain keywords + error → Load BOTH domain + error skills
3. Specific crate keywords → Route to crate-specific skill if exists
4. General concept keywords → Route to meta-question skill
```

---

## Sub-Files Reference

| File | Content |
|------|---------|
| `examples/workflow.md` | Workflow examples |
| `integrations/os-checker.md` | OS-Checker integration |
