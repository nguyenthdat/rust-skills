---
name: domain-ios
description: "Use when Rust runs on iOS or iPadOS: which crates for UIKit, Keychain, logging, Swift bindings, and how to build. Keywords: iOS, iPhone, iPad, UIKit, SwiftUI, Swift, XCFramework, objc2-ui-kit, Xcode, App Store"
disable-model-invocation: true
---

# iOS

> **Layer 3: Domain Constraints**

**Default: Rust as a static library in an XCFramework, UI in SwiftUI**, with bindings from BoltFFI (`ffi-boltffi`).
Call Apple frameworks from Rust through the `objc2` family, as on macOS (`domain-macos`).

| Need | Crate |
|------|-------|
| Bindings for Swift | `boltffi` |
| UIKit and other frameworks | `objc2` + `objc2-ui-kit`, `objc2-<framework>` |
| Keychain | `security-framework` |
| Face ID, Touch ID | `objc2-local-authentication` |
| Main queue | `dispatch2` |
| System log | `tracing-oslog` (building needs Xcode) |
| Audio | `cpal` |

```bash
rustup target add aarch64-apple-ios aarch64-apple-ios-sim   # device, simulator
boltffi pack apple --release
```

```rust,crates
use objc2::MainThreadMarker;
use objc2_ui_kit::UIDevice;
use security_framework::passwords::set_generic_password;

pub fn system_version(mtm: MainThreadMarker) -> String {
    UIDevice::currentDevice(mtm).systemVersion().to_string()
}

pub fn save_token(token: &[u8]) -> Result<(), security_framework::base::Error> {
    set_generic_password("com.example.app", "token", token)
}
```

## Rules of the System

- Linking and signing need a Mac with Xcode. `cargo check --target aarch64-apple-ios` works anywhere.
- UIKit is main-thread only. `MainThreadMarker` proves it at compile time.
- No child processes, and no code generated at run time (JIT) in App Store apps.
- The app is suspended soon after it leaves the screen. Finish or save work when it goes to the background.
- Files stay in the app's own container. Get the paths from the system, never hard-code them.
- Match `IPHONEOS_DEPLOYMENT_TARGET` to the Xcode project.
