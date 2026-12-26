---
name: domain-linux
description: "Use when Rust code calls Linux itself: which crates for syscalls, D-Bus, systemd, io_uring, eBPF, sandboxing, input devices. Keywords: Linux, syscall, rustix, nix, D-Bus, zbus, systemd, journald, io_uring, epoll, inotify, netlink, eBPF, aya, Landlock, seccomp, Wayland, evdev"
disable-model-invocation: true
---

# Linux

> **Layer 3: Domain Constraints**. A window app starts at `domain-desktop`.

**Default: `rustix` for system calls, `zbus` for everything that speaks D-Bus.** Use `nix` for what `rustix` leaves out,
such as `fork` and signal handlers. Use `libc` last.

| Need | Crate |
|------|-------|
| System calls | `rustix`, then `nix` |
| D-Bus services | `zbus` |
| Tell systemd "ready", watchdog | `sd-notify` |
| Control systemd units | `zbus_systemd` |
| Journal | `tracing-journald` |
| Desktop portals (file picker, screenshot) | `ashpd` |
| Stored secrets | `oo7` |
| Async disk and network I/O at high rates | `io-uring` |
| File changes | `inotify`, or `notify` for several systems |
| Network interfaces and routes | `rtnetlink` |
| `/proc` | `procfs` |
| Input devices / USB | `evdev` / `nusb` |
| Audio | `pipewire`, `alsa` |
| Wayland client | `smithay-client-toolkit` |
| eBPF | `aya` |
| Sandbox: files / system calls / capabilities | `landlock` / `seccompiler` / `caps` |
| Own filesystem | `fuser` |

```rust,crates
use landlock::{
    ABI, Access, AccessFs, Ruleset, RulesetAttr, RulesetCreatedAttr, RulesetStatus, path_beneath_rules,
};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    println!("kernel {}", rustix::system::uname().release().to_string_lossy());

    let abi = ABI::V5;
    let status = Ruleset::default()
        .handle_access(AccessFs::from_all(abi))?
        .create()?
        .add_rules(path_beneath_rules(["/usr", "/etc"], AccessFs::from_read(abi)))?
        .restrict_self()?;
    if status.ruleset == RulesetStatus::NotEnforced {
        eprintln!("Landlock is off in this kernel");
    }

    assert!(std::fs::read("/etc/hostname").is_ok());
    assert!(std::fs::write("/tmp/blocked", "x").is_err());
    Ok(())
}
```

## Rules of the System

- Distributions differ in kernel and glibc. Check features at run time and keep a fallback.
- A binary needs the glibc it was built with, or newer. Build on the oldest one you support, or for `-musl`.
- After `fork` in a threaded program, only async-signal-safe calls are allowed until `exec`. Prefer `Command`.
- Inside a service, stop on `SIGTERM`.
- Follow the XDG directories for config, data and cache.
- Ask for one capability, not root.
