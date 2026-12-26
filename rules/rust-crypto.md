---
name: rust-crypto
description: "Rust cryptography: reviewed libraries, post-quantum key exchange, no primitives of your own."
# TTSR: rust-skills `domain-crypto`.
# Condition: a cryptography crate added to Cargo.toml.
condition:
  - '(?m)^[ \t]*(?:aws-lc-rs|ring|openssl|aes-gcm|aes|chacha20poly1305|argon2|scrypt|pbkdf2|bcrypt|rsa|ed25519-dalek|x25519-dalek|p256|ml-kem|ml-dsa|x-wing|dryoc|orion)[ \t]*='
scope:
  - tool:edit(Cargo.toml)
  - tool:write(Cargo.toml)
trigger: manual # Antigravity only; omp uses `condition`
---

# Rust cryptography

Read `skill://domain-crypto` before you write this code: which library to use, key exchange that resists quantum computers, key derivation, nonces and file format.

If you have read it, move on.
