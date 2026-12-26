# Trigger Keywords Index

Complete mapping of keywords to skills.

---

## Error Codes → Skills

| Error Code | Description | Route To |
|------------|-------------|----------|
| E0382 | Use of moved value | m01-ownership |
| E0597 | Lifetime too short | m01-ownership |
| E0506 | Cannot assign to borrowed | m01-ownership |
| E0507 | Cannot move out of borrowed | m01-ownership |
| E0515 | Return local reference | m01-ownership |
| E0716 | Temporary value dropped | m01-ownership |
| E0106 | Missing lifetime specifier | m01-ownership |
| E0596 | Cannot borrow as mutable | m03-mutability |
| E0499 | Multiple mutable borrows | m03-mutability |
| E0502 | Borrow conflict | m03-mutability |
| E0277 | Trait bound not satisfied | m04-zero-cost / m07-concurrency |
| E0308 | Type mismatch | m04-zero-cost |
| E0599 | No method found | m04-zero-cost |
| E0038 | Trait not dyn compatible | m04-zero-cost |
| E0433 | Cannot find crate/module | design-ecosystem |

---

## Keywords → Skills

### Layer 1: Language Mechanics

| Keywords | Route To |
|----------|----------|
| ownership, borrow, lifetime, move, moved value | m01-ownership |
| Box, Rc, Arc, RefCell, Cell, smart pointer | m02-resource |
| mut, mutable, interior mutability | m03-mutability |
| generic, trait, inline, monomorphization | m04-zero-cost |
| type state, phantom, newtype, PhantomData | m05-type-driven |
| Result, Option, Error, panic, ?, anyhow, thiserror | m06-error-handling |
| Send, Sync, thread, async, await, channel, tokio | m07-concurrency |
| unsafe, FFI, extern, raw pointer, transmute | unsafe-checker |

### Layer 2: Design Choices

| Keywords | Route To |
|----------|----------|
| domain model, DDD, business logic | design-domain |
| performance, optimization, benchmark, profiling | design-performance |
| crate, dependency, interop, ecosystem | design-ecosystem |
| RAII, Drop, resource lifecycle | design-lifecycle |
| domain error, retry, circuit breaker, recovery | design-domain-error |
| mental model, how to think, learning Rust | design-mental-model |
| anti-pattern, common mistake, pitfall, code smell | design-anti-pattern |

### Layer 3: Domain Constraints

| Keywords | Route To |
|----------|----------|
| fintech, trading, decimal, currency, payment | domain-fintech |
| web, HTTP, REST, axum, actix, handler | domain-web |
| CLI, command line, clap, terminal | domain-cli |
| kubernetes, docker, grpc, microservice | domain-cloud-native |
| embedded, no_std, microcontroller, firmware | domain-embedded |
| ML, tensor, model, inference, ndarray, MLOps | domain-ml |
| desktop app, GUI, GPUI | domain-desktop |
| macOS, AppKit, objc2, Keychain, launchd | domain-macos |
| Windows API, Win32, COM, registry, Windows service | domain-windows |
| Linux syscall, D-Bus, systemd, io_uring, eBPF, Landlock | domain-linux |
| Android, NDK, JNI, logcat | domain-android |
| iOS, UIKit, Swift, XCFramework | domain-ios |
| IoT, sensor, mqtt, edge | domain-iot |
| chromiumoxide, headless Chrome, WebDriver, scraping | domain-browser |
| encryption, password vault, Argon2id, post-quantum, ML-KEM | domain-crypto |
| data warehouse, ETL, DataFusion, Polars, Parquet, Iceberg | domain-data |
| Bevy, ECS, physics, wgpu | domain-game |
| Rust for Linux, kernel module, device driver, eBPF | domain-kernel |
| TCP, UDP, QUIC, hyper, TLS, DNS, smoltcp | domain-network |
| Pingora, load balancer, API gateway | domain-proxy |

---

## Chinese Keywords → Skills

| 中文关键词 | Route To |
|------------|----------|
| 所有权, 借用, 生命周期 | m01-ownership |
| 智能指针 | m02-resource |
| 可变性, 内部可变性 | m03-mutability |
| 泛型, 特征, 零成本抽象 | m04-zero-cost |
| 类型状态, 新类型 | m05-type-driven |
| 错误处理, 结果类型 | m06-error-handling |
| 并发, 异步, 线程安全 | m07-concurrency |
| 不安全, FFI | unsafe-checker |
| 领域模型 | design-domain |
| 性能优化, 基准测试 | design-performance |
| 生态系统, 依赖 | design-ecosystem |
| 资源生命周期, RAII | design-lifecycle |
| 领域错误 | design-domain-error |
| 心智模型, 如何思考 | design-mental-model |
| 反模式, 常见错误 | design-anti-pattern |

---

## Query Patterns → Actions

| Pattern | Action |
|---------|--------|
| "比较 X 和 Y" / "compare" / "vs" | Load the skill for each side, answer with a recommendation |
| Domain + Error (e.g., "交易系统 E0382") | Load both the domain and the error skill |
| Single error code (e.g., "E0382") | Direct lookup |
| Single version query (e.g., "tokio 版本") | Direct lookup |
| status/kind/mode as string, `match` on strings | m05-type-driven `enum-first.md` |
| "design pattern", "state machine", "builder" | design-patterns |
| Verus, proof, formal verification | design-verify |
| fuzzing, cargo-fuzz, proptest | unsafe-checker `fuzzing-and-audit.md` |

---

## Priority Rules

When multiple skills match, use this priority:

1. **Error codes** take highest priority (direct mapping)
2. **Domain keywords** + error → load BOTH domain skill and error skill
3. **Comparison queries** → load multiple skills
4. **General keywords** → route to most specific skill

### Conflict Resolution

| Conflict | Resolution |
|----------|------------|
| unsafe in design-ecosystem vs unsafe-checker | unsafe-checker (more specific) |
| error in m06 vs design-domain-error | m06 for general, design-domain-error for domain-specific |
| RAII in m01 vs design-lifecycle | design-lifecycle for design, m01 for implementation |

---

## Related Documents

| Document | Purpose |
|----------|---------|
| [skills-index.md](./skills-index.md) | Complete skill catalog with descriptions |
| [meta-questions.md](./meta-questions.md) | Meta-question category definitions |
| [domain-extensions.md](./domain-extensions.md) | Domain-specific code ranges |

### Framework

| File | Purpose |
|------|---------|
| [../_meta/reasoning-framework.md](../_meta/reasoning-framework.md) | How to trace through cognitive layers |

### Router

| File | Purpose |
|------|---------|
| [../skills/rust-router/SKILL.md](../skills/rust-router/SKILL.md) | Implements these routing rules |
