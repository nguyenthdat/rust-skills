---
name: rust-design-patterns
description: "Use when choosing how to structure Rust code or applying a design pattern. Keywords: design pattern, architecture, state machine, typestate, builder, strategy, command, visitor, observer, factory, singleton, dependency injection, actor, RAII guard, newtype, parse don't validate, sealed trait, extension trait, functional core, enum dispatch, GoF, 设计模式, 状态机, 策略模式, 建造者模式, 架构"
source: https://rust-unofficial.github.io/patterns/ + https://rust-lang.github.io/api-guidelines/
disable-model-invocation: true
---

# Rust Design Patterns

> **Layer 2: Design Choices**

**Start with a function, a struct and an enum.** Add a pattern only when it removes a problem you have now.
Many classic object-oriented patterns are a language feature in Rust.

## Pick by problem

| Problem | Pattern |
|---------|---------|
| A value is one of a fixed set | Enum, see `../m05-type-driven/enum-first.md` |
| An object moves through states at run time | [Enum state machine](#enum-state-machine) |
| Calls must happen in a fixed order, known at compile time | [Typestate](#typestate) |
| The same check is repeated all over the code | [Parse, don't validate](#parse-dont-validate) |
| A constructor has many optional settings | [Options struct, then builder](#options-struct-then-builder) |
| Behaviour must be swappable | [Strategy](#strategy-choose-the-lightest) |
| Cleanup must run on every exit path | [RAII guard](#raii-guard) |
| Many tasks change one piece of state | [Actor](#actor) |
| Logic is hard to test because of I/O | [Functional core](#functional-core-imperative-shell) |
| Borrow errors on one big struct | [Split the struct](#split-the-struct) |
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

## Enum state machine

Use it when the state is stored, sent, or decided at run time. Each state owns only its own data. The transition
takes `self`, so the old state is gone.

```rust
#[derive(Debug, PartialEq, Eq)]
pub enum Download {
    Idle,
    Running { received: u64, total: u64 },
    Done { total: u64 },
}

#[derive(Debug, Clone, Copy)]
pub enum Event {
    Start { total: u64 },
    Chunk(u64),
}

#[derive(Debug, PartialEq, Eq)]
pub struct InvalidTransition;

impl Download {
    pub fn on(self, event: Event) -> Result<Self, InvalidTransition> {
        match (self, event) {
            (Self::Idle, Event::Start { total }) => Ok(Self::Running { received: 0, total }),
            (Self::Running { received, total }, Event::Chunk(n)) => {
                let received = received + n;
                if received >= total {
                    Ok(Self::Done { total })
                } else {
                    Ok(Self::Running { received, total })
                }
            }
            (Self::Idle, Event::Chunk(_))
            | (Self::Running { .. } | Self::Done { .. }, Event::Start { .. })
            | (Self::Done { .. }, Event::Chunk(_)) => Err(InvalidTransition),
        }
    }
}
```

Behind `&mut self`, take the state out with `std::mem::replace(&mut self.state, State::Idle)`, then store the new one.

## Typestate

Use it for a short, fixed protocol inside one function or API. A wrong order does not compile. Do not use it when
the state must sit in a collection or a database: use the enum.

```rust
use std::marker::PhantomData;

pub struct Unsigned;
pub struct Signed;

pub struct Request<S> {
    body: String,
    _state: PhantomData<S>,
}

impl Request<Unsigned> {
    #[must_use]
    pub fn new(body: String) -> Self {
        Self { body, _state: PhantomData }
    }

    #[must_use]
    pub fn sign(self, key: &str) -> Request<Signed> {
        Request { body: format!("{}.{key}", self.body), _state: PhantomData }
    }
}

impl Request<Signed> {
    #[must_use]
    pub fn send(self) -> usize {
        self.body.len()
    }
}
```

## Parse, don't validate

Check once, and return a type that proves it. Functions that take `Port` never check again.

```rust
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Port(u16);

#[derive(Debug, PartialEq, Eq)]
pub enum PortError {
    Reserved(u16),
}

impl TryFrom<u16> for Port {
    type Error = PortError;

    fn try_from(n: u16) -> Result<Self, Self::Error> {
        if n < 1024 { Err(PortError::Reserved(n)) } else { Ok(Self(n)) }
    }
}

impl Port {
    #[must_use]
    pub const fn get(self) -> u16 {
        self.0
    }
}
```

With serde, add `#[serde(try_from = "u16")]`, or deserialization goes around the check.

## Options struct, then builder

1. Up to about three required arguments: plain `new(a, b)`.
2. Optional settings with defaults: public fields and `Default`.
3. Checks at the end, or a published API that must grow: a builder. With many fields and `bon` already in the
   project, derive it.

```rust
use std::time::Duration;

#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub enum Cache {
    #[default]
    Use,
    Bypass,
}

#[derive(Debug, Clone)]
pub struct FetchOptions {
    pub timeout: Duration,
    pub cache: Cache,
}

impl Default for FetchOptions {
    fn default() -> Self {
        Self { timeout: Duration::from_secs(30), cache: Cache::default() }
    }
}

#[must_use]
pub fn no_cache() -> FetchOptions {
    FetchOptions { cache: Cache::Bypass, ..Default::default() }
}
```

## Strategy: choose the lightest

| Situation | Use |
|-----------|-----|
| One operation, chosen by the caller | closure: `impl Fn(&Item) -> bool` |
| Closed set, chosen from config or CLI | `enum` with a method that matches |
| Several operations, known at compile time | generic `T: Trait` |
| Open set: plugins, mixed list built at run time | `Box<dyn Trait>` |

A trait with one implementation, and no test double or second user, is a struct with extra steps. Remove it.

## RAII guard

`Drop` runs on return, `?` and panic. For a one-off cleanup use `DropGuard` (1.100). `Drop` cannot return an error or
await, so offer an explicit `close()` / `commit()` as well when those matter.

```rust
use std::fs;
use std::io;
use std::mem::DropGuard;
use std::path::Path;

pub fn write_atomic(tmp: &Path, dst: &Path, data: &[u8]) -> io::Result<()> {
    let cleanup = DropGuard::new(tmp, |tmp| {
        let _ = fs::remove_file(tmp); // best effort: the first error is already on its way up
    });
    fs::write(tmp, data)?;
    fs::rename(tmp, dst)?;
    DropGuard::dismiss(cleanup); // associated function, not a method
    Ok(())
}
```

## Actor

One task owns the state, and others send it an enum of messages. No lock, no `Arc<Mutex<_>>`, and all changes are in
one `match`. Use a bounded channel so a slow owner slows its senders.

```rust
use std::sync::mpsc::{Receiver, Sender, SyncSender, sync_channel};
use std::thread;

pub enum Msg {
    Add(u64),
    Total { reply: Sender<u64> },
}

fn run(rx: Receiver<Msg>) {
    let mut total = 0;
    for msg in rx {
        match msg {
            Msg::Add(n) => total += n,
            Msg::Total { reply } => {
                let _ = reply.send(total); // the caller may have gone away
            }
        }
    }
}

#[must_use]
pub fn spawn() -> SyncSender<Msg> {
    let (tx, rx) = sync_channel(64);
    thread::spawn(move || run(rx));
    tx
}
```

With tokio: `mpsc::channel(64)` for messages and `oneshot` for the reply. For a counter use an atomic. For a map that
is read often and changed briefly, a `Mutex` or `RwLock` is simpler than an actor.

## Functional core, imperative shell

Put decisions in pure functions that take values and return values, often an enum of actions. A thin outer layer does
the I/O. Tests then need no mocks.

```rust
use std::time::Duration;

#[derive(Debug, PartialEq, Eq)]
pub enum Action {
    Retry { after: Duration },
    GiveUp,
}

/// Pure: no clock, no network, no sleep.
#[must_use]
pub fn next_action(attempt: u32, max: u32) -> Action {
    if attempt >= max {
        Action::GiveUp
    } else {
        Action::Retry { after: Duration::from_millis(100 << attempt.min(6)) }
    }
}
```

## Split the struct

If two methods need different fields at the same time, group the fields into smaller structs. The borrow checker
tracks separate fields. This is better than `clone()` or `RefCell`.

```rust
pub struct Index(Vec<String>);
pub struct Stats(usize);

pub struct App {
    index: Index,
    stats: Stats,
}

impl Stats {
    fn record(&mut self, word: &str) {
        self.0 += word.len();
    }
}

impl App {
    pub fn scan(&mut self) {
        for word in &self.index.0 {
            self.stats.record(word); // borrows `stats`, not all of `self`
        }
    }
}
```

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
| Enum or string, newtype, phantom types | m05-type-driven |
| Entities, value objects, aggregates | m09-domain |
| Static or dynamic dispatch | m04-zero-cost |
| Channels, locks, async | m07-concurrency |
| Error enum design | m06-error-handling, m13-domain-error |
| Drop, pools, lazy init | m12-lifecycle |
