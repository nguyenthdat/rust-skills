---
name: design-patterns
description: "Use when choosing how to structure Rust code or applying a design pattern. Keywords: design pattern, architecture, state machine, typestate, builder, strategy, command, visitor, observer, factory, singleton, dependency injection, actor, RAII guard, graceful shutdown, arena, index, graph, ports and adapters, hexagonal, newtype, parse don't validate, sealed trait, extension trait, functional core, enum dispatch, GoF, 设计模式, 状态机, 策略模式, 建造者模式, 架构"
source: https://rust-unofficial.github.io/patterns/ + https://rust-lang.github.io/api-guidelines/
disable-model-invocation: true
---

# Rust Design Patterns

> **Layer 2: Design Choices**

**Start with a function, a struct and an enum.** Add a pattern only when it removes a problem you have now.
Many classic object-oriented patterns are a language feature in Rust.

Compiled code for each linked pattern is in [`patterns.md`](patterns.md) or [`structure.md`](structure.md).

## Pick by problem

| Problem | Pattern |
|---------|---------|
| A value is one of a fixed set | Enum, see `../mechanic-type-driven/enum-first.md` |
| An object moves through states at run time | [Enum state machine](patterns.md#enum-state-machine) |
| Calls must happen in a fixed order, known at compile time | [Typestate](patterns.md#typestate) |
| The same check is repeated all over the code | [Parse, don't validate](patterns.md#parse-dont-validate) |
| A constructor has many optional settings | [Options struct, then builder](patterns.md#options-struct-then-builder) |
| Behaviour must be swappable | [Strategy](#strategy-choose-the-lightest) |
| Cleanup must run on every exit path | [RAII guard](patterns.md#raii-guard) |
| Many tasks change one piece of state | [Actor](patterns.md#actor) |
| Logic is hard to test because of I/O | [Functional core](patterns.md#functional-core-imperative-shell) |
| A service must stop without losing work | [Graceful shutdown](structure.md#graceful-shutdown) |
| Graph, parent links, objects that refer to each other | [Arena and index](structure.md#arena-and-index) |
| The core must not depend on a database or an outside service | [Ports and adapters](structure.md#ports-and-adapters) |
| Borrow errors on one big struct | [Split the struct](patterns.md#split-the-struct) |
| Add methods to a type you do not own | Extension trait `FooExt` |
| Others may call your trait but not implement it | Sealed trait: private supertrait |

## Classic pattern → Rust

| Classic | In Rust |
|---------|---------|
| State | Enum state machine, or typestate |
| Strategy | Closure or generic parameter; enum if the set is closed |
| Command | Enum with data, plus one `match` that runs it. Easy to log, queue and serialize |
| Visitor | `match` on an enum. A visitor trait only for large trees with many passes (`syn`) |
| Observer | Channel (`mpsc`, `broadcast`, `watch`) instead of a list of callbacks |
| Factory | Associated function `new` / `from_x`, or a `match` on an enum |
| Singleton | Pass `&Deps` down. `LazyLock` only for constant data such as a compiled regex |
| Decorator | Wrapper generic over the inner type (`BufReader<R>`, tower layers) |
| Adapter | Newtype, or a `From` / trait impl |
| Template method | Trait with provided methods, or a function that takes closures |
| Iterator | `impl Iterator`, `std::iter::from_fn`, `successors` |
| Inheritance | Composition: fields, delegation, small traits. Never `Deref` to a "base class" |

## Strategy: choose the lightest

| Situation | Use |
|-----------|-----|
| One operation, chosen by the caller | closure: `impl Fn(&Item) -> bool` |
| Closed set, chosen from config or CLI | `enum` with a method that matches |
| Several operations, known at compile time | generic `T: Trait` |
| Open set: plugins, mixed list built at run time | `Box<dyn Trait>` |

A trait with one implementation, and no test double or second user, is a struct with extra steps. Remove it.

## Avoid

| Avoid | Because | Instead |
|-------|---------|---------|
| `Deref` to imitate inheritance | Surprising method lookup | Field plus delegation |
| A trait for every struct | Indirection with no second user | Concrete type |
| `Manager` / `Helper` / `Util` types with no state | A namespace in disguise | Module with functions |
| Generic parameters "for later" | Slow builds, hard errors | Concrete type until a second use exists |
| `Arc<Mutex<BigState>>` passed everywhere | Contention, unclear ownership | Actor, or smaller locks |
| `#![deny(warnings)]` in source | A new compiler breaks the build | `build.warnings = "deny"` in CI (1.97) |

## Related Skills

| When | See |
|------|-----|
| Enum or string, newtype, phantom types | mechanic-type-driven |
| Entities, value objects, aggregates | design-domain |
| Static or dynamic dispatch | mechanic-zero-cost |
| Channels, locks, async | mechanic-concurrency |
| Error enum design | mechanic-error-handling, design-domain-error |
| Drop, pools, lazy init | design-lifecycle |
