# WebAssembly for the Web

Use Wasm for heavy computing in the browser, for code shared with a Rust server, or for a UI written in Rust.

| Need | Use |
|------|-----|
| A library of plain functions for TypeScript | BoltFFI's wasm target: see `ffi-boltffi` |
| Call JavaScript and browser APIs | `wasm-bindgen`, `js-sys`, `web-sys` (enable one feature per API) |
| Web UI in Rust | `leptos` |
| Build, bundle and serve an app | `trunk` |
| npm package built on `wasm-bindgen` | `wasm-pack` (maintained again, in the `wasm-bindgen` organization) |
| Run Wasm outside the browser | `wasmtime` |

## App

`trunk serve` for development, `trunk build --release` for the files to publish. Trunk downloads the matching
`wasm-bindgen` tool and `wasm-opt`.

```html
<!DOCTYPE html>
<html>
  <head><title>Clicks</title><link data-trunk rel="rust" data-wasm-opt="z" /></head>
  <body></body>
</html>
```

```rust,crates
// leptos = { version = "0.8", features = ["csr"] }
use leptos::{mount::mount_to_body, prelude::*};

#[component]
fn App() -> impl IntoView {
    let count = RwSignal::new(0_u32);
    view! {
        <button on:click=move |_| count.update(|n| *n += 1)>"Clicks: " {count}</button>
        <p>{move || if count.get() > 2 { "Many" } else { "Few" }}</p>
    }
}

fn main() {
    console_error_panic_hook::set_once();
    mount_to_body(App);
}
```

## Size

```toml
[profile.release]
opt-level = "z"
lto = true
codegen-units = 1
panic = "abort"
```

- This took the app above from 109 KB to 73 KB, 30 KB with gzip.
- Do not set `strip = true`. It removes the section that lists the Wasm features in use, and `wasm-opt` then fails.
- Measure the file after `wasm-bindgen` and `wasm-opt`, not the one in `target/`.
- `opt-level = "z"` can cost speed. Use `3` for number crunching and measure.

## Threads and Blocking

- Wasm called on the main thread freezes the page until it returns. Run long work in a Web Worker, or split it.
- `std::thread::spawn` fails on `wasm32-unknown-unknown`. Do not block on a future; use `spawn_local`.
- `rayon` works through `wasm-bindgen-rayon`, but needs a nightly compiler, a rebuilt `std`, and a page served with the
  COOP and COEP headers. Use one worker first.

## Panics

A panic aborts and leaks what was allocated; it cannot be caught with the stable toolchain. Return `Result<_, JsError>` from
exported functions, and install `console_error_panic_hook` to see the message in the console.

## Outside the Browser

Limit untrusted modules in memory and work. Fuel is deterministic; epoch interruption costs less.

```rust,crates
use wasmtime::{Config, Engine, Instance, Module, Store, StoreLimits, StoreLimitsBuilder};

/// Calls `run(input)` of an untrusted module with no imports, 16 MiB of memory and bounded work.
fn run_plugin(wasm: &[u8], input: i32) -> wasmtime::Result<i32> {
    let engine = Engine::new(Config::new().consume_fuel(true))?;
    let module = Module::new(&engine, wasm)?;
    let limits: StoreLimits = StoreLimitsBuilder::new().memory_size(16 << 20).build();
    let mut store = Store::new(&engine, limits);
    store.limiter(|limits| limits);
    store.set_fuel(10_000_000)?;
    let instance = Instance::new(&mut store, &module, &[])?;
    let run = instance.get_typed_func::<i32, i32>(&mut store, "run")?;
    run.call(&mut store, input)
}
```
