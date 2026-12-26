---
name: rust-verify
description: "Use when proving Rust code correct or deciding between proofs and tests. Keywords: Verus, formal verification, proof, requires, ensures, invariant, vstd, cargo verus, unit test vs proof, 形式化验证, chứng minh code"
disable-model-invocation: true
---

# Verify: Prove the Core, Test the Glue

**Prefer [Verus](https://github.com/verus-lang/verus) proofs over unit tests for logic. Keep tests for glue code.**

| Code | Check with |
|------|------------|
| Pure logic: arithmetic, limits, state transitions, data structures | Verus |
| Glue: I/O, config, wiring, argument order, calls between modules | Tests that run the real path |
| Parsers, `unsafe` | Fuzzing, see `../unsafe-checker/fuzzing-and-audit.md` |

Do not add unit tests that repeat what a proof already covers.

## Proofs Do Not Replace Glue Tests

One trial on a quant codebase (2026-12-26), with 34 bugs planted:

| Check | Caught |
|-------|--------|
| Verus | 25 |
| Old unit tests | 27 |
| New test suite | 31 |

All 9 bugs that Verus missed were in the glue code. A proof says nothing about code outside it, so **glue still needs tests**.

## Example

```rust,crates
use vstd::prelude::*;

verus! {

pub enum OrderError {
    TooLarge,
}

/// Position after a buy, never above `limit`.
pub fn buy(position: u64, qty: u64, limit: u64) -> (res: Result<u64, OrderError>)
    requires
        position <= limit,
    ensures
        match res {
            Ok(new) => new == position + qty && new <= limit,
            Err(OrderError::TooLarge) => position + qty > limit,
        },
{
    if qty > limit - position {
        return Err(OrderError::TooLarge);
    }
    Ok(position + qty)
}

} // verus!
```

Writing `qty > limit` instead of `qty > limit - position` fails the proof.

## Workflow

1. Install a [release](https://github.com/verus-lang/verus/releases) and the Rust toolchain it asks for.
2. `cargo verus new --lib <name>`, or add `vstd` (exact version) and `[package.metadata.verus] verify = true`.
3. Move the logic into pure functions. Write `requires` and `ensures` from the spec, not from the code.
4. Run `cargo verus verify`; use `cargo verus focus` to skip dependencies.
5. List every `assume`, `admit` and `external_body`: Verus trusts them without proof, so cover them with tests.

Verus is still changing: pin its version and check the [guide](https://verus-lang.github.io/verus/guide/) for syntax.
