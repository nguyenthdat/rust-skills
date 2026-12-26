---
name: rust-verus
description: "Rust code proved with Verus: prove the logic, and still test the glue code around it."
# TTSR: rust-skills `rust-verify`.
# Condition: a `verus!` block or a `vstd` import.
condition:
  - '\bverus![ \t]*\{'
  - '\bvstd::'
scope:
  - tool:edit(*.rs)
  - tool:write(*.rs)
trigger: manual # Antigravity only; omp uses `condition`
---

# Rust with Verus

Read `skill://rust-verify` if you have not yet: what to prove, what to test, and the Rust version Verus needs.

A proof covers only the code inside it. The code that connects proved parts to I/O, parsing and callers still needs tests.
