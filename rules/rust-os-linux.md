---
name: rust-os-linux
description: "Rust on Linux: `rustix` before `nix` and `libc`, `zbus` for D-Bus, and the crate for each kernel feature."
# TTSR: rust-skills `domain-linux`.
# Conditions: Linux-only crates in Cargo.toml, or raw `libc::` calls and `nix`/`std::os::linux` paths in Rust source.
condition:
  - '(?m)^[ \t]*(?:libc|nix|rustix|zbus|dbus|io-uring|tokio-uring|inotify|rtnetlink|procfs|evdev|landlock|seccompiler|caps|aya|sd-notify|fuser|ashpd|oo7)[ \t]*='
  - '\blibc::[a-z]\w*\('
  - '\b(?:nix|rustix|std::os::linux)::'
scope:
  - tool:edit(*.rs)
  - tool:write(*.rs)
  - tool:edit(Cargo.toml)
  - tool:write(Cargo.toml)
trigger: manual # Antigravity only; omp uses `condition`
---

# Rust on Linux

Read `skill://domain-linux` if you have not yet: it lists the crate for each need and the rules of the system.

- System calls: `rustix`, then `nix`, then `libc`. D-Bus: `zbus`, not `dbus`.
- Check kernel features at run time and keep a fallback.

If the crate you added is already the one listed there, or the code follows an existing choice, move on.
