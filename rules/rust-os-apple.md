---
name: rust-os-apple
description: "Rust on macOS and iOS: the `objc2` family instead of `cocoa`/`objc`/`block`, with main-thread and signing rules."
# TTSR: rust-skills `domain-macos`, `domain-ios`.
# Conditions: old or current Apple binding crates in Cargo.toml, or their paths in Rust source.
condition:
  - '(?m)^[ \t]*(?:cocoa|objc|block|dispatch|icrate|objc2[\w-]*|security-framework|endpoint-sec)[ \t]*='
  - '\b(?:cocoa|objc|objc2(?:_\w+)?|security_framework|endpoint_sec)::'
scope:
  - tool:edit(*.rs)
  - tool:write(*.rs)
  - tool:edit(Cargo.toml)
  - tool:write(Cargo.toml)
trigger: manual # Antigravity only; omp uses `condition`
---

# Rust on macOS and iOS

Read `skill://domain-macos` or `skill://domain-ios` if you have not yet: they list the crate for each need and the rules of the system.

- Use `objc2` with `objc2-<framework>`, `block2` and `dispatch2`, not `cocoa`, `objc`, `block` or `dispatch`.
- AppKit and UIKit run on the main thread only; pass a `MainThreadMarker`.

If existing code already depends on the older crates and the task is not to migrate it, move on.
