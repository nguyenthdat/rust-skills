# Skills Index

Complete index of all rust-skills with descriptions.

---

## Meta-Question Skills (Layer 1: Language Mechanics)

| ID | Name | Core Question | Key Concepts |
|----|------|---------------|--------------|
| mechanic-ownership | Ownership & Lifetimes | "Who owns this memory, when is it freed?" | ownership, borrowing, lifetime, move, E0382, E0597 |
| mechanic-resource | Resource Management | "How to balance determinism vs flexibility?" | Box, Rc, Arc, Cell, RefCell, smart pointers |
| mechanic-mutability | Mutability | "Where are the immutability boundaries?" | mut, interior mutability, E0596, E0499, E0502 |
| mechanic-zero-cost | Zero-Cost Abstraction | "What can the compiler optimize away?" | generics, trait, inline, monomorphization, E0277, E0308 |
| mechanic-type-driven | Type-Driven Design | "How do types encode constraints?" | enum vs string, type state, phantom data, newtype |
| mechanic-error-handling | Error Handling | "Are failures expected or exceptional?" | Result, Option, panic, ?, anyhow, thiserror |
| mechanic-concurrency | Concurrency | "How to ensure concurrency safety at compile time?" | Send, Sync, async, await, thread, channel |

## Meta-Question Skills (Layer 2: Design Choices)

| ID | Name | Core Question | Key Concepts |
|----|------|---------------|--------------|
| design-domain | Domain Modeling | "How do domain rules become types?" | DDD, domain model, business logic |
| design-performance | Performance Optimization | "What are the performance bottlenecks?" | profiling, optimization, benchmark |
| design-ecosystem | Ecosystem Integration | "How to integrate with existing systems?" | crate, interop, bindings, FFI |
| design-lifecycle | Resource Lifecycle | "What are domain-specific resource patterns?" | RAII, Drop, resource patterns |
| design-domain-error | Domain Error Strategy | "What are domain failure and recovery strategies?" | domain errors, retry, circuit breaker |
| design-mental-model | Mental Models | "What is the correct mental model?" | mental models, learning, how to think |
| design-anti-pattern | Anti-Patterns | "What are common cognitive pitfalls?" | anti-patterns, common mistakes, pitfalls |

---

## Core Skills

| Name | Description | Key Triggers |
|------|-------------|--------------|
| rust-router | Master router for ALL Rust questions | Rust, cargo, rustc, crate, error codes |
| rust-learner | Rust version and crate information | version, changelog, crate info |
| coding-guidelines | Code style and best practices | style, naming, clippy, formatting |
| design-patterns | Pick and write the right pattern | design pattern, state machine, builder, strategy, actor |
| rust-modern-features | Rust 1.86 → 1.101 features | never type, let chains, new std APIs, MSRV |
| unsafe-checker | Unsafe code review and FFI guidance | unsafe, FFI, raw pointer, transmute |
| design-verify | Prove logic with Verus, test the glue | Verus, proof, requires, ensures |
| rust-obfuscate | Make a binary harder to reverse, only on "obfuscate" | obfstr, strip, trim-paths, LLVM pass |

---

## Domain Skills (Layer 3: Domain Constraints)

| Name | Focus Area | Key Concepts |
|------|------------|--------------|
| domain-fintech | Financial Technology | Decimal, trading, currency, audit |
| domain-web | Web Development | HTTP, REST, axum, actix, handler |
| domain-cli | CLI Applications | clap, terminal, command line |
| domain-cloud-native | Cloud-Native | kubernetes, docker, grpc, microservice |
| domain-embedded | Embedded Systems | no_std, microcontroller, firmware |
| domain-ml | Machine Learning | tensor, model, inference, ndarray |
| domain-desktop | Desktop Apps | GPUI Kit, GUI, native window |
| domain-macos | macOS | macOS, AppKit, objc2, Keychain, launchd |
| domain-windows | Windows | Windows API, Win32, COM, registry, Windows service |
| domain-linux | Linux | Linux syscall, D-Bus, systemd, io_uring, eBPF, Landlock |
| domain-android | Android | Android, NDK, JNI, logcat |
| domain-ios | iOS | iOS, UIKit, Swift, XCFramework |
| domain-iot | Internet of Things | sensor, mqtt, embedded, edge |
| domain-browser | Browser Automation | chromiumoxide, headless Chrome, WebDriver, scraping |
| domain-crypto | Cryptography | encryption, password vault, Argon2id, post-quantum, ML-KEM |
| domain-data | Data Engineering | data warehouse, ETL, DataFusion, Polars, Parquet, Iceberg |
| domain-game | Games | Bevy, ECS, physics, wgpu |
| domain-kernel | Kernel | Rust for Linux, kernel module, device driver, eBPF |
| domain-network | Network Programming | TCP, UDP, QUIC, hyper, TLS, DNS, smoltcp |
| domain-proxy | Reverse Proxy | Pingora, load balancer, API gateway |

---

## Utility Skills

| Name | Description |
|------|-------------|
| core-dynamic-skills | Dynamic skill loading and management |
| core-fix-skill-docs | Fix and update skill documentation |
| rust-skill-creator | Create new skills |

---

## Related Documents

| Document | Purpose |
|----------|---------|
| [triggers-index.md](./triggers-index.md) | Keyword-to-skill mapping |
| [meta-questions.md](./meta-questions.md) | Meta-question category definitions |
| [domain-extensions.md](./domain-extensions.md) | Domain-specific code ranges |

### Framework

| File | Purpose |
|------|---------|
| [../_meta/reasoning-framework.md](../_meta/reasoning-framework.md) | Cognitive layer tracing |

### Router

| File | Purpose |
|------|---------|
| [../skills/rust-router/SKILL.md](../skills/rust-router/SKILL.md) | Master routing logic with priority rules |
