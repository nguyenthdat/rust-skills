---
name: design-anti-pattern
description: "Use when reviewing code for anti-patterns. Keywords: stringly typed, anti-pattern, common mistake, pitfall, code smell, bad practice, code review, is this an anti-pattern, better way to do this, common mistake to avoid, why is this bad, idiomatic way, beginner mistake, fighting borrow checker, clone everywhere, unwrap in production, should I refactor, 反模式, 常见错误, 代码异味, 最佳实践, 地道写法"
disable-model-invocation: true
---

# Anti-Patterns

> **Layer 2: Design Choices**

## Core Question

**Is this pattern hiding a design problem?**

When reviewing code:
- Is this solving the symptom or the cause?
- Is there a more idiomatic approach?
- Does this fight or flow with Rust?

---

## Anti-Pattern → Better Pattern

| Anti-Pattern | Why Bad | Better |
|--------------|---------|--------|
| `.clone()` everywhere | Hides ownership issues | Proper references or ownership |
| `.unwrap()` in production | Runtime panics | `?`, `expect`, or handling |
| `Rc` when single owner | Unnecessary overhead | Simple ownership |
| `unsafe` for convenience | UB risk | Find safe pattern |
| OOP via `Deref` | Misleading API | Composition, traits |
| Strings for a fixed set (`status: String`, `&[&str]`) | Typos compile, cases are missed | `enum`, see `../mechanic-type-driven/enum-first.md` |
| `_ =>` on your own enum | Hides a new variant | List the variants |
| Giant match arms | Unmaintainable | Extract to methods |
| `String` parameter that is only read | Allocation waste | `&str` |
| Ignoring `#[must_use]` | Lost errors | Handle or `let _ =` |

---

## Thinking Prompt

When seeing suspicious code:

1. **Is this symptom or cause?**
   - Clone to avoid borrow? → Ownership design issue
   - Unwrap "because it won't fail"? → Unhandled case

2. **What would idiomatic code look like?**
   - References instead of clones
   - Iterators instead of index loops
   - Pattern matching instead of flags

3. **Does this fight Rust?**
   - Fighting borrow checker → restructure
   - Excessive unsafe → find safe pattern

---

## Trace Up ↑

To design understanding:

```
"Why does my code have so many clones?"
    ↑ Ask: Is the ownership model correct?
    ↑ Check: design-domain (data flow design)
    ↑ Check: mechanic-ownership (reference patterns)
```

| Anti-Pattern | Trace To | Question |
|--------------|----------|----------|
| Clone everywhere | mechanic-ownership | Who should own this data? |
| Unwrap everywhere | mechanic-error-handling | What's the error strategy? |
| Rc everywhere | design-domain | Is ownership clear? |
| Fighting lifetimes | design-domain | Should data structure change? |

---

## Trace Down ↓

To implementation (Layer 1):

```
"Replace clone with proper ownership"
    ↓ mechanic-ownership: Reference patterns
    ↓ mechanic-resource: Smart pointer if needed

"Replace unwrap with proper handling"
    ↓ mechanic-error-handling: ? operator
    ↓ mechanic-error-handling: expect with message
```

---

## Top 5 Beginner Mistakes

| Rank | Mistake | Fix |
|------|---------|-----|
| 1 | Clone to escape borrow checker | Use references |
| 2 | Unwrap in production | Propagate with `?` |
| 3 | Strings for status, kind, mode | `enum`, parsed once at the edge |
| 4 | Index loops | Use iterators |
| 5 | Fighting lifetimes | Restructure to own data |

## Code Smell → Refactoring

| Smell | Indicates | Refactoring |
|-------|-----------|-------------|
| Many `.clone()` | Ownership unclear | Clarify data flow |
| Many `.unwrap()` | Error handling missing | Add proper handling |
| `pub` fields that must agree | Invariant can break | Private fields, or one enum |
| Deep nesting | Complex logic | Extract methods |
| Long functions | Multiple responsibilities | Split |
| Several `bool`s and `Option`s describing one state | Impossible states allowed | State enum with data |
| Same `match` on strings in many places | Missing type | Enum with methods |

---

## Common Error Patterns

| Error | Anti-Pattern Cause | Fix |
|-------|-------------------|-----|
| E0382 use after move | Cloning vs ownership | Proper references |
| Panic in production | Unwrap everywhere | ?, matching |
| Slow performance | Needless allocation | `&str`, `Cow` |
| Borrow checker fights | Wrong structure | Restructure |
| Memory bloat | Rc/Arc everywhere | Simple ownership |

---

## Deprecated → Better

| Deprecated | Better |
|------------|--------|
| Index-based loops | `.iter()`, `.enumerate()` |
| `collect::<Vec<_>>()` only to loop once | Keep the iterator in a named variable |
| Manual unsafe cell | `Cell`, `RefCell` |
| `mem::transmute` for casts | `From` / `TryFrom`; `as` only when truncation is meant |
| Custom linked list | `Vec`, `VecDeque` |
| `lazy_static!` | `std::sync::LazyLock` |

---

## Quick Review Checklist

- [ ] No `.clone()` without justification
- [ ] No `.unwrap()` in library code
- [ ] No `pub` fields with invariants
- [ ] No index loops when iterator works
- [ ] No string where the valid values are a fixed set (use an enum)
- [ ] No `String` parameter where `&str` suffices
- [ ] No ignored `#[must_use]` warnings
- [ ] No `unsafe` without SAFETY comment

---

## Related Skills

| When | See |
|------|-----|
| Ownership patterns | mechanic-ownership |
| Error handling | mechanic-error-handling |
| Choosing a pattern | design-patterns |
| Mental models | design-mental-model |
| Performance | design-performance |
