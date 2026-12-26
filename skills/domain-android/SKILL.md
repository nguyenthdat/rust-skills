---
name: domain-android
description: "Use when Rust runs on Android: which crates for JNI, NDK, activity, logcat, keystore, and how to build. Keywords: Android, NDK, JNI, cargo-ndk, android-activity, logcat, jniLibs, Kotlin, Gradle, 16 KB page"
disable-model-invocation: true
---

# Android

> **Layer 3: Domain Constraints**

**Default: Rust as a `cdylib` inside a Kotlin app**, with bindings from BoltFFI (`ffi-boltffi`) and `cargo-ndk` for the
build. Write JNI by hand only to call Android's own Java APIs from Rust.

| Need | Crate |
|------|-------|
| Bindings for Kotlin | `boltffi` |
| Call Java APIs from Rust | `jni` 0.22 |
| NDK: assets, native window, media, sensors | `ndk` |
| App or game with no Kotlin | `android-activity` |
| Logcat | `paranoid-android` for `tracing`, `android_logger` for `log` |
| Android Keystore | `android-native-keyring-store` |
| TLS with the system's certificates | `rustls-platform-verifier` |
| Audio | `cpal` |

```bash
rustup target add aarch64-linux-android x86_64-linux-android   # phone, emulator
cargo ndk -t arm64-v8a -t x86_64 -o app/src/main/jniLibs build --release
```

An app with no Kotlin:

```rust,crates
use android_activity::{AndroidApp, MainEvent, PollEvent};
use std::time::Duration;

#[unsafe(no_mangle)]
fn android_main(app: AndroidApp) {
    // Runs again whenever the Activity is recreated. init_once is safe to repeat.
    android_logger::init_once(
        android_logger::Config::default().with_max_level(log::LevelFilter::Info),
    );
    let mut running = true;
    while running {
        app.poll_events(Some(Duration::from_millis(500)), |event| {
            if let PollEvent::Main(MainEvent::Destroy) = event {
                running = false;
            }
        });
    }
}
```

## Rules of the System

- Google Play requires 16 KB page support. NDK r28 and newer do it by default; older ones need
  `-Wl,-z,max-page-size=16384`. Check every `.so`, also from dependencies.
- A Rust thread must attach to the JVM before it calls Java. On such a thread `FindClass` does not see app classes:
  look them up earlier and keep a global reference.
- A panic must not cross into Java. Turn errors into Java exceptions.
- stdout and stderr are discarded. Set up logcat first.
- Android can kill the app in the background at any time. Save state when it pauses.
- Permissions are asked from the Kotlin or Java side.
