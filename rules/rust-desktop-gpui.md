---
name: rust-desktop-gpui
description: "Rust desktop apps: GPUI Kit (`gpui-kit`) is the default UI crate, and the only UI dependency."
# TTSR: rust-skills `domain-desktop`.
# Condition: another desktop UI crate, or raw `gpui`/`gpui-component`, added to Cargo.toml.
condition:
  - '(?m)^[ \t]*(?:gpui|gpui-component|egui|eframe|iced|slint|tauri|dioxus|dioxus-desktop|gtk4|druid|floem|xilem)[ \t]*='
scope:
  - tool:edit(Cargo.toml)
  - tool:write(Cargo.toml)
trigger: manual # Antigravity only; omp uses `condition`
---

# Rust desktop UI: GPUI Kit first

The default for a desktop app is `gpui-kit`. It pins and re-exports the matching GPUI, so `gpui` and `gpui-component` are not added next to it. Read `skill://domain-desktop` before writing UI code.

If the project already uses another UI crate, or the user asked for one, move on.
