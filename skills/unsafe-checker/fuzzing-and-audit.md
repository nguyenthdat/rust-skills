# Fuzzing and Unsafe Audit

## May I Use `unsafe`?

Only for FFI, a low-level abstraction that safe Rust cannot express, or a bottleneck shown by a benchmark
(`rules/general-01-no-abuse.md`, `rules/general-02-not-for-perf.md`). Go through `checklists/before-unsafe.md` first.
A crate that needs none should say so:

```toml
[lints.rust]
unsafe_code = "forbid"
```

## Audit

1. List it: `rg -n '\bunsafe\b' -g '*.rs'` for your code, `cargo geiger` for dependencies.
2. Review each block with `checklists/review-unsafe.md`.
3. Run the tests under Miri: `cargo +nightly miri test`. It only sees code that the tests run, and most FFI does not work.
4. Fuzz every safe function that wraps `unsafe` and takes outside data.
5. Repeat when the block, or the code its `SAFETY:` comment relies on, changes.

## Which Tool

| Tool | Use for | Runs |
|------|---------|------|
| `proptest` | A property over typed inputs: round trip, invariant, same result as a simple version | In `cargo test`, on stable |
| `cargo-fuzz` | Parsers, decoders, and unsafe code fed with bytes | Long runs, needs nightly; AddressSanitizer is on by default |

## proptest

```rust,crates
use proptest::prelude::*;

proptest! {
    #[test]
    fn round_trip(body in prop::collection::vec(any::<u8>(), 0..=255)) {
        let bytes = frame::encode(&body).unwrap();
        prop_assert_eq!(frame::decode(&bytes), Some(&body[..]));
    }
}
```

Commit the `proptest-regressions/` files: they replay past failures.

## cargo-fuzz

```bash
cargo install cargo-fuzz
cargo +nightly fuzz init -t decode
cargo +nightly fuzz run decode -- -max_total_time=60
```

```rust,crates
#![no_main]
use libfuzzer_sys::fuzz_target;

fuzz_target!(|bytes: &[u8]| {
    if let Some(body) = frame::decode(bytes) {
        assert_eq!(frame::encode(body).as_deref(), bytes.get(..=body.len()));
    }
});
```

Turn each crash from `fuzz/artifacts/` into a regression test.
