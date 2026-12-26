---
name: domain-desktop
description: "Use when building desktop GUI apps in Rust. Keywords: desktop app, GUI, native window, GPUI, gpui-kit, gpui-component, 桌面应用, ứng dụng desktop"
disable-model-invocation: true
---

# Desktop Domain

> **Layer 3: Domain Constraints**

**Default: [GPUI Kit](https://github.com/longbridge/gpui-kit)** (macOS, Windows, Linux, WebAssembly).

```toml
[dependencies]
gpui-kit = "1"   # 1.1.0 on 2026-12-21
```

It is the only UI dependency. It pins the matching GPUI and re-exports it, so do not add `gpui` or `gpui-component`.

| Path | What |
|------|------|
| `gpui_kit::*` | GPUI |
| `gpui_kit::component` | Styled components (Button, Input, Table, Dock, ...) |
| `gpui_kit::base` | Unstyled behavior, for your own design system |
| `gpui_kit::assets` | Default icons |

## Minimal App

```rust,crates
use gpui_kit::component::{button::*, label::Label, *};
use gpui_kit::*;

struct Counter {
    count: u32,
}

impl Render for Counter {
    fn render(&mut self, _: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        div()
            .v_flex()
            .gap_2()
            .size_full()
            .items_center()
            .justify_center()
            .child(Label::new(format!("Count: {}", self.count)))
            .child(Button::new("add").primary().label("Add").on_click(cx.listener(
                |this, _, _, cx| {
                    this.count += 1;
                    cx.notify(); // redraw
                },
            )))
    }
}

fn main() {
    gpui_kit::application()
        .with_assets(gpui_kit::assets::Assets) // icons are blank without it
        .run(|cx| {
            gpui_kit::init(cx); // before any component
            gpui_kit::open_window(WindowOptions::default(), cx, |_, cx| {
                cx.new(|_| Counter { count: 0 })
            })
            .detach_and_log_err(cx);
        });
}
```

## Before Writing Code

The API moves fast. Check the current version and signatures at the source, not from memory:
[docs](https://gpui-kit.com), [docs.rs](https://docs.rs/gpui-kit), and the `examples/` and `skills/` folders of the repo.
Older `gpui` or `gpui-component` examples may not compile as they are.
