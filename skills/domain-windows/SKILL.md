---
name: domain-windows
description: "Use when Rust code calls Windows itself: which crates for Win32, COM, WinRT, registry, services, ETW, drivers. Keywords: Windows, Win32, WinAPI, COM, WinRT, registry, Windows service, ETW, WMI, WDK, MSVC"
disable-model-invocation: true
---

# Windows

> **Layer 3: Domain Constraints**. A window app starts at `domain-desktop`.

**Default: Microsoft's [windows-rs](https://github.com/microsoft/windows-rs) crates.** Take the small crate for the job
first, then `windows` for everything else. Do not start with `winapi`: it is no longer maintained.

| Need | Crate |
|------|-------|
| Win32, COM, WinRT | `windows` (one feature per namespace) |
| Raw C calls only, fast build, `no_std` | `windows-sys` |
| Registry | `windows-registry` |
| Write a service | `windows-services`; `windows-service` to also install and control it |
| Windows version | `windows-version` |
| Credential Manager | `windows-native-keyring-store` + `keyring-core` |
| ETW events | `tracing-etw` |
| WMI queries | `wmi` |
| Manifest / icon and version info | `embed-manifest` / `winresource` |
| Drivers | `wdk` |
| Build from Linux or macOS | `cargo-xwin` |

```rust,crates
use windows::Win32::System::SystemInformation::GetTickCount64;
use windows_registry::CURRENT_USER;

fn main() -> windows::core::Result<()> {
    let key = CURRENT_USER.create(r"Software\Example\App")?;
    key.set_string("theme", "dark")?;
    println!("theme: {}", key.get_string("theme")?);

    // SAFETY: GetTickCount64 has no preconditions.
    let up = unsafe { GetTickCount64() };
    println!("up {} s", up / 1000);
    Ok(())
}
```

## Rules of the System

- Paths and strings are UTF-16: `w!("...")` for literals, `HSTRING` or `OsStrExt::encode_wide` for the rest.
- Handles have an owner: use `OwnedHandle`, or a guard that calls the matching close function.
- COM must be initialized on each thread that uses it, and many objects stay on that thread.
- Read the last error right after the failing call.
- A service has no console, another account and `System32` as its directory. Use absolute paths.
- GUI programs need `#![windows_subsystem = "windows"]`, or a console window opens.
- Prefer the `-msvc` target. `+crt-static` removes the need for the VC++ runtime.
