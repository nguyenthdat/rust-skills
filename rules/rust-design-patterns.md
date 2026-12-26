---
name: rust-design-patterns
description: "Rust: classic patterns written the Rust way: enum or generic over a trait-object hierarchy, options struct before builder."
# TTSR: rust-skills `rust-design-patterns`.
# Condition: a type or trait named after a classic pattern.
condition:
  - '\b(?:struct|enum|trait)[ \t]+\w*(?:Builder|Factory|Visitor|Observer|Strategy|Singleton|Decorator|Mediator|StateMachine)\b'
scope:
  - tool:edit(*.rs)
  - tool:write(*.rs)
trigger: manual # Antigravity only; omp uses `condition`
---

# Rust design patterns

You named a type after a classic pattern. Many of them are shorter in Rust: a closed set is an `enum`, a strategy is a closure or a generic, a singleton is a value passed in. `skill://rust-design-patterns` has the table and the code.

If the pattern fits as written, or the name comes from an existing API, move on.
