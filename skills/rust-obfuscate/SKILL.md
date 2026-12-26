---
name: rust-obfuscate
description: "Obfuscate a Rust binary so it is harder to reverse engineer. Load ONLY when the user says the word \"obfuscate\" (or \"obfuscation\", \"làm rối code\"). Do NOT load for a plain release build, binary size, security or licensing request."
disable-model-invocation: true
---

# Obfuscate Rust Code

Obfuscation buys time. It does not make reversing impossible: whoever has the binary can still run and debug it.
**Keys, passwords and decisions that must hold belong on a server**, not in the binary.

## 1. Remove What Rust Leaves Behind

Do this first. It costs nothing at run time and removes the easiest clues.

```toml
[profile.dist]
inherits = "release"
strip = "symbols"
lto = "fat"
codegen-units = 1
panic = "abort"        # only if nothing uses catch_unwind
trim-paths = "object"  # 1.101
```

Build with `cargo build --profile dist`. Keep an unstripped build in private to read crash reports.

What `strings` still found in a small test program (Linux x86-64):

| Clue | `release` | `dist` | `dist` + string macro | + nightly flags |
|------|-----------|--------|-----------------------|-----------------|
| Function names | yes | no | no | no |
| Home directory path | yes | no | no | no |
| String literals | yes | yes | no | no |
| Type and field names from `derive(Debug)` | yes | yes | yes | no |
| Source file names, dependency names and versions | yes | yes | yes | no |
| `expect` and panic messages | yes | yes | yes | no |

The nightly flags rebuild `std`:

```bash
RUSTFLAGS="-Zlocation-detail=none -Zfmt-debug=none -Zunstable-options -Cpanic=immediate-abort" \
cargo +nightly build --profile dist -Zbuild-std=std -Zbuild-std-features= --target x86_64-unknown-linux-gnu
```

`{:?}` then prints nothing and a panic gives no message. Pin the nightly date.

On stable: no `derive(Debug)` on sensitive types, plain names for them, and error codes in place of messages.

## 2. Hide Strings

```rust,crates
use obfstr::obfstr;

fn endpoint() -> String {
    obfstr!("https://api.example.com/v1").to_owned()
}
```

| Crate | Use for |
|-------|---------|
| `obfstr` 0.4 | Default. Small, no run-time dependency. Set `OBFSTR_SEED` per release |
| `cryptify` 3 | Strings plus dummy loops around a statement. Set `CRYPTIFY_KEY`, or a known default is used |

- `assert!(obfstr!("x") == y)` leaks the literal: `assert!` stores its own source text. Bind to a variable first.
- The text is in memory while in use, so a debugger still sees it.

## 3. Hide the Logic

Only for the few functions worth protecting, never the whole program or a hot loop.

| Way | Notes |
|-----|-------|
| LLVM pass: [amice](https://github.com/fuqiuluo/amice) | Control-flow flattening, virtualization. Nightly `-Zllvm-plugins`, Linux and macOS; its LLVM must match `rustc -vV` |
| Commercial protector working on the binary | When the LLVM pass does not fit the target, such as Windows |

Turn on one pass at a time. A pass may skip a function silently, so check the result.

Packed or virtualized binaries are often flagged by antivirus. Sign releases, and check the store's rules.

## 4. Verify

1. Search the shipped file: `strings -a app | grep -iE 'secret_name|/home/|\.rs|expected text'`.
2. Open it in Ghidra and look for the protected function, as an attacker would.
3. Run the full test suite against the obfuscated build, and compare speed and size.
4. Report what is still visible.
