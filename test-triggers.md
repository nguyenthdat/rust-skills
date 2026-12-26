# Rust Skills Trigger Test Checklist

> Run these queries in a project that has rust-skills installed, and verify the correct skill is triggered.

## How to Test

1. Go to a Rust project directory with rust-skills plugin installed
2. Run each query below with `claude -p "query"`
3. Check if the expected skill is triggered (shown in Claude Code status line)

---

## Layer 1: Language Mechanics

## Ownership (m01-ownership)

| Query | Expected Skill |
|-------|----------------|
| `E0382 错误怎么解决` | m01-ownership |
| `value moved after use` | m01-ownership |
| `borrowed value does not live long enough` | m01-ownership |
| `怎么解决借用错误` | m01-ownership |
| `lifetime annotation` | m01-ownership |
| `E0597 lifetime too short` | m01-ownership |

## Resource (m02-resource)

| Query | Expected Skill |
|-------|----------------|
| `Arc 和 Rc 区别` | m02-resource |
| `Box vs Rc vs Arc` | m02-resource |
| `smart pointer 选择` | m02-resource |
| `shared ownership` | m02-resource |

## Mutability (m03-mutability)

| Query | Expected Skill |
|-------|----------------|
| `E0499 multiple mutable borrows` | m03-mutability |
| `E0502 borrow conflict` | m03-mutability |
| `E0596 cannot borrow as mutable` | m03-mutability |
| `Cell vs RefCell` | m03-mutability |
| `interior mutability` | m03-mutability |

## Zero-Cost (m04-zero-cost)

| Query | Expected Skill |
|-------|----------------|
| `E0277 trait bound not satisfied` | m04-zero-cost |
| `generic vs trait object` | m04-zero-cost |
| `monomorphization` | m04-zero-cost |
| `E0308 type mismatch` | m04-zero-cost |
| `E0282 type annotations needed` | m04-zero-cost |

## Type-Driven (m05-type-driven)

| Query | Expected Skill |
|-------|----------------|
| `newtype pattern` | m05-type-driven |
| `PhantomData 用法` | m05-type-driven |
| `type state pattern` | m05-type-driven |
| `零大小类型 ZST` | m05-type-driven |
| `marker trait` | m05-type-driven |

## Error Handling (m06-error-handling)

| Query | Expected Skill |
|-------|----------------|
| `什么时候用 panic` | m06-error-handling |
| `Result vs Option` | m06-error-handling |
| `thiserror 怎么用` | m06-error-handling |
| `anyhow vs eyre` | m06-error-handling |
| `error propagation` | m06-error-handling |

## Concurrency (m07-concurrency)

| Query | Expected Skill |
|-------|----------------|
| `cannot be sent between threads` | m07-concurrency |
| `async await 怎么用` | m07-concurrency |
| `Send Sync trait` | m07-concurrency |
| `deadlock 怎么避免` | m07-concurrency |
| `如何在线程间共享数据` | m07-concurrency |

---

## Layer 2: Design Choices

## Domain Modeling (design-domain)

| Query | Expected Skill |
|-------|----------------|
| `DDD in Rust` | design-domain |
| `domain model 设计` | design-domain |
| `aggregate root` | design-domain |
| `value object vs entity` | design-domain |
| `领域建模` | design-domain |

## Performance (design-performance)

| Query | Expected Skill |
|-------|----------------|
| `Rust 性能优化` | design-performance |
| `benchmark 怎么写` | design-performance |
| `criterion 用法` | design-performance |
| `cache locality` | design-performance |
| `零拷贝 zero copy` | design-performance |

## Ecosystem (design-ecosystem)

| Query | Expected Skill |
|-------|----------------|
| `推荐什么 crate` | design-ecosystem |
| `依赖选择` | design-ecosystem |
| `crate 对比` | design-ecosystem |
| `Cargo.toml 依赖管理` | design-ecosystem |
| `feature flags 用法` | design-ecosystem |

## Lifecycle (design-lifecycle)

| Query | Expected Skill |
|-------|----------------|
| `RAII pattern` | design-lifecycle |
| `Drop trait 实现` | design-lifecycle |
| `资源释放顺序` | design-lifecycle |
| `scopeguard 用法` | design-lifecycle |
| `析构函数` | design-lifecycle |

## Domain Error (design-domain-error)

| Query | Expected Skill |
|-------|----------------|
| `retry 策略` | design-domain-error |
| `circuit breaker 实现` | design-domain-error |
| `错误恢复模式` | design-domain-error |
| `backoff 重试` | design-domain-error |
| `错误分类处理` | design-domain-error |

## Mental Model (design-mental-model)

| Query | Expected Skill |
|-------|----------------|
| `怎么学 Rust` | design-mental-model |
| `Rust 思维方式` | design-mental-model |
| `从 Java 转 Rust` | design-mental-model |
| `所有权心智模型` | design-mental-model |
| `为什么 Rust 这样设计` | design-mental-model |

## Anti-Pattern (design-anti-pattern)

| Query | Expected Skill |
|-------|----------------|
| `常见 Rust 错误` | design-anti-pattern |
| `code smell Rust` | design-anti-pattern |
| `Rust 反模式` | design-anti-pattern |
| `不要这样写 Rust` | design-anti-pattern |
| `clone 滥用` | design-anti-pattern |

---

## Core Skills

## Unsafe (unsafe-checker)

| Query | Expected Skill |
|-------|----------------|
| `unsafe 代码怎么写` | unsafe-checker |
| `FFI 绑定` | unsafe-checker |
| `SAFETY comment` | unsafe-checker |
| `raw pointer` | unsafe-checker |
| `how to call C functions` | unsafe-checker |

## Version/Crate (rust-learner)

| Query | Expected Skill |
|-------|----------------|
| `tokio 最新版本` | rust-learner |
| `Rust 1.85 有什么新特性` | rust-learner |
| `serde 文档` | rust-learner |
| `crate info` | rust-learner |

## Code Style (coding-guidelines)

| Query | Expected Skill |
|-------|----------------|
| `Rust 命名规范` | coding-guidelines |
| `clippy warning` | coding-guidelines |
| `rustfmt 配置` | coding-guidelines |
| `P.NAM.01` | coding-guidelines |

## Router (rust-router)

| Query | Expected Skill |
|-------|----------------|
| `分析这个问题的意图` | rust-router |
| `意图分析` | rust-router |
| `这是什么类型的 Rust 问题` | rust-router |

## Layer 3: Domain Constraints

## Domains

| Query | Expected Skill |
|-------|----------------|
| `kubernetes operator in Rust` | domain-cloud-native |
| `decimal 精度计算` | domain-fintech |
| `机器学习 tensor` | domain-ml |
| `IoT sensor` | domain-iot |
| `axum web server` | domain-web |
| `clap CLI argument` | domain-cli |
| `no_std embedded` | domain-embedded |

---

## Quick Test Commands

```bash
# Layer 1: Language Mechanics
claude -p "E0382 错误怎么解决"           # m01-ownership
claude -p "E0499 multiple mutable borrows" # m03-mutability
claude -p "newtype pattern"              # m05-type-driven
claude -p "Send Sync trait"              # m07-concurrency

# Layer 2: Design Choices
claude -p "DDD in Rust"                  # design-domain
claude -p "benchmark 怎么写"              # design-performance
claude -p "推荐什么 crate"                # design-ecosystem
claude -p "RAII pattern"                 # design-lifecycle
claude -p "circuit breaker 实现"          # design-domain-error
claude -p "怎么学 Rust"                   # design-mental-model
claude -p "常见 Rust 错误"                # design-anti-pattern

# Core Skills
claude -p "unsafe 代码怎么写"             # unsafe-checker
claude -p "tokio 最新版本"                # rust-learner
claude -p "Rust 命名规范"                 # coding-guidelines

# Layer 3: Domains
claude -p "axum web server"              # domain-web
claude -p "decimal 精度计算"              # domain-fintech
```

## Expected Behavior

When a skill triggers correctly, you should see:
1. The skill name in Claude Code's status line
2. Response content that matches the skill's expertise
3. References to patterns/rules from that skill

## Troubleshooting

If skills don't trigger:
1. Ensure rust-skills plugin is installed: `claude /plugins`
2. Check plugin path is correct
3. Verify SKILL.md files have `description:` field with keywords
4. Try more specific keywords from the skill description
