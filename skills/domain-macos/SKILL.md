---
name: domain-macos
description: "Use when Rust code calls macOS itself: which crates for AppKit, Keychain, launchd, login items, Endpoint Security. Keywords: macOS, Mac, AppKit, Cocoa, objc2, Keychain, LaunchAgent, Touch ID, notarization"
disable-model-invocation: true
---

# macOS

> **Layer 3: Domain Constraints**. A window app starts at `domain-desktop`.

**Default: the `objc2` family.** One crate per framework (`objc2-app-kit`, `objc2-metal`, ...), one feature per class.
Do not start with `cocoa`, `objc` or `block`: `objc2` replaces them.

| Need | Crate |
|------|-------|
| Any Apple framework | `objc2` + `objc2-<framework>`, `block2` for callbacks |
| Keychain, certificates | `security-framework` |
| Grand Central Dispatch | `dispatch2` |
| Touch ID | `objc2-local-authentication` |
| Start at login, helper daemon | `smappservice-rs` (macOS 13+) |
| System log | `tracing-oslog` (building needs Xcode tools) |
| Process and file monitoring | `endpoint-sec` (needs an entitlement from Apple) |
| `.plist` files | `plist` |
| File changes | `notify` |

```rust,crates
use objc2::MainThreadMarker;
use objc2_app_kit::NSApplication;
use objc2_foundation::NSProcessInfo;
use security_framework::passwords::{get_generic_password, set_generic_password};

fn main() -> Result<(), security_framework::base::Error> {
    set_generic_password("com.example.app", "token", b"secret")?;
    let secret = get_generic_password("com.example.app", "token")?;
    println!("{} bytes on {}", secret.len(), NSProcessInfo::processInfo().operatingSystemVersionString());

    let mtm = MainThreadMarker::new().expect("AppKit runs on the main thread");
    let app = NSApplication::sharedApplication(mtm);
    app.run();
    Ok(())
}
```

## Rules of the System

- AppKit is main-thread only. `MainThreadMarker` proves it at compile time; go back with `dispatch2`.
- Wrap long loops that create Objective-C objects in `autoreleasepool`.
- Screen recording, accessibility, camera and similar need the user's consent, tied to the app's signature.
- Apps shipped outside the App Store must be signed with a Developer ID and notarized.
- Ship `aarch64-apple-darwin`; join it with `x86_64-apple-darwin` through `lipo` if Intel Macs matter.
