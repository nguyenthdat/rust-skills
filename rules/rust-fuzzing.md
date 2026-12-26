---
name: rust-fuzzing
description: "Rust fuzz targets and property tests: what to fuzz, how to run it, and how to audit the `unsafe` behind it."
# TTSR: rust-skills `unsafe-checker/fuzzing-and-audit.md`.
# Condition: a cargo-fuzz target or a proptest block.
condition:
  - '\b(?:fuzz_target|proptest)![ \t]*[({]'
scope:
  - tool:edit(*.rs)
  - tool:write(*.rs)
trigger: manual # Antigravity only; omp uses `condition`
---

# Rust fuzzing and property tests

Read `skill://unsafe-checker/fuzzing-and-audit.md` if you have not yet: when to use cargo-fuzz, proptest and Miri, and the audit steps for `unsafe`.

If the target already follows it, move on.
