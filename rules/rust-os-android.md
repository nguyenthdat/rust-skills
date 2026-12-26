---
name: rust-os-android
description: "Rust on Android: BoltFFI and `cargo-ndk` first, `jni` only to call Java, 16 KB pages, logcat."
# TTSR: rust-skills `domain-android`.
# Conditions: Android crates in Cargo.toml, or JNI, NDK and android_main code in Rust source.
condition:
  - '(?m)^[ \t]*(?:jni|ndk|ndk-sys|ndk-glue|ndk-context|android-activity|android_logger|paranoid-android)[ \t]*='
  - '\b(?:jni|ndk|android_activity)::|\bfn[ \t]+(?:android_main|JNI_OnLoad|Java_\w+)\b'
scope:
  - tool:edit(*.rs)
  - tool:write(*.rs)
  - tool:edit(Cargo.toml)
  - tool:write(Cargo.toml)
trigger: manual # Antigravity only; omp uses `condition`
---

# Rust on Android

Read `skill://domain-android` if you have not yet: it lists the crate for each need and the rules of the system.

- Kotlin bindings come from BoltFFI. Use `jni` to call Java APIs from Rust. `ndk-glue` is replaced by `android-activity`.
- Every `.so` needs 16 KB alignment: NDK r28 or newer, or `-Wl,-z,max-page-size=16384`.

If this is already in place, move on.
