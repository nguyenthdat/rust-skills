---
name: design-verify
description: "Use when proving Rust code correct or deciding between proofs and tests. Keywords: Verus, Lean, Aeneas, Charon, formal verification, proof, theorem, requires, ensures, invariant, vstd, cargo verus, unit test vs proof, integration test, 形式化验证, chứng minh code"
disable-model-invocation: true
---

# Verify: Prove What Matters, Test Everything

**Proofs, unit tests and integration tests are used together. Find the important logic, and require a proof there.**

| Layer | Catches | Misses |
|-------|---------|--------|
| Unit tests | Wrong results for chosen inputs, a wrong understanding of the spec | Inputs nobody thought of |
| Proof (Verus or Lean) | Any input that breaks the stated contract, overflow | A wrong contract, and all code outside it |
| Integration tests | Wiring, argument order, config, I/O | Rare values deep in the logic |

Parsers and `unsafe` also get fuzzing, see `../unsafe-checker/fuzzing-and-audit.md`.

## What Needs a Proof

Before you write the code, name the logic that needs one, and say so in the plan. It needs a proof if a mistake:

- loses money or data, or breaks a safety or access rule;
- is silent: the result looks normal;
- sits in arithmetic near limits, a state machine, or an invariant that many callers rely on.

Do not prove glue, I/O, UI or simple mapping. Move important logic out of them into pure functions, then prove those.

## Both Are Needed

One trial on a quant codebase (2026-12-26), with 34 bugs planted:

| Check | Caught |
|-------|--------|
| Verus | 25 |
| Old unit tests | 27 |
| New test suite | 31 |

All 9 bugs that Verus missed were in the glue code. Proven functions keep their unit tests: those check the contract itself.

## Verus or Lean

| Use | When |
|-----|------|
| **Verus** (default) | The proof is on the Rust code itself, and an SMT solver does most of it |
| **Lean with Aeneas** | The proof needs real mathematics or induction that the solver cannot find. Charon and Aeneas translate safe Rust to Lean |
| **Lean model** | Aeneas cannot translate the code, or you prove the algorithm before the code. The model is not the code: test both on the same inputs |

Both trust the caller to meet the precondition. Unproven code must check it before the call, and a test must cover that check.

## Verus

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

1. Install a [release](https://github.com/verus-lang/verus/releases) and the Rust toolchain it asks for.
2. `cargo verus new --lib <name>`, or add `vstd` (exact version) and `[package.metadata.verus] verify = true`.
3. Move the logic into pure functions. Write `requires` and `ensures` from the spec, not from the code.
4. Run `cargo verus verify`; use `cargo verus focus` to skip dependencies.
5. List every `assume`, `admit` and `external_body`: Verus trusts them without proof, so cover them with tests.

Verus is still changing: pin its version and check the [guide](https://verus-lang.github.io/verus/guide/) for syntax.

## Lean

The same function in plain Rust, translated by Aeneas, needs only this proof:

```lean
/-- Same contract as the Verus version: no overflow, never above the limit. -/
theorem buy_spec (position qty limit : Std.U64) (start : position.val ≤ limit.val) :
    buy position qty limit ⦃ res =>
      match res with
      | .Ok new => new.val = position.val + qty.val ∧ new.val ≤ limit.val
      | .Err .TooLarge => limit.val < position.val + qty.val ⦄ := by
  unfold buy
  step*
```

`charon cargo --preset=aeneas`, then `aeneas -backend lean <crate>.llbc`. Both have nightly builds on GitHub, and Charon calls itself
beta: pin them, with the Lean version that Aeneas asks for. No `unsafe` or concurrency yet. In CI, translate again and fail on a
difference. Reject `sorry`, and check `#print axioms`.
