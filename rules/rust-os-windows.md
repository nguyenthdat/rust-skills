---
name: rust-os-windows
description: "Rust on Windows: Microsoft's windows-rs crates instead of `winapi`, the small crate for the job first."
# TTSR: rust-skills `domain-windows`.
# Conditions: Windows binding crates in Cargo.toml, or their paths in Rust source.
condition:
  - '(?m)^[ \t]*(?:winapi|winreg|windows|windows-[\w-]+|wmi|wdk)[ \t]*='
  - '\b(?:winapi|winreg|windows|windows_(?:sys|registry|services?|core))::'
scope:
  - tool:edit(*.rs)
  - tool:write(*.rs)
  - tool:edit(Cargo.toml)
  - tool:write(Cargo.toml)
trigger: manual # Antigravity only; omp uses `condition`
---

# Rust on Windows

Read `skill://domain-windows` if you have not yet: it lists the crate for each need and the rules of the system.

- Use `windows-registry`, `windows-services` and the other small crates first, then `windows`. Not `winapi`.
- Handles have an owner: `OwnedHandle` or a guard. Read the last error right after the failing call.

If existing code already depends on `winapi` and the task is not to migrate it, move on.
