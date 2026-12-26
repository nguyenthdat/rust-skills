---
name: domain-crypto
description: "Use when Rust code encrypts, signs, hashes passwords, stores secrets or exchanges keys, and must resist quantum computers. Keywords: cryptography, encryption, decrypt, AEAD, XChaCha20-Poly1305, AES-GCM, nonce, Argon2id, password hashing, master password, password manager, vault, key derivation, HKDF, post-quantum, PQC, quantum, ML-KEM, ML-DSA, Kyber, X25519, X-Wing, hybrid key exchange, digital signature, aws-lc-rs, rustls, zeroize, secrecy, constant time, mã hóa, mật mã, máy tính lượng tử, 加密"
disable-model-invocation: true
---

# Cryptography

> **Layer 3: Domain Constraints**

**Default: `aws-lc-rs` for public-key work, `chacha20poly1305` for data, `argon2` for passwords.** Combine finished
constructions; never invent a primitive or a protocol.

Quantum computers break RSA, ECDH, X25519, ECDSA and Ed25519. Traffic recorded today can be decrypted then. Symmetric
encryption and hashes are far less affected: use 256-bit keys.

| Need | Use |
|------|-----|
| Encrypt data | XChaCha20-Poly1305, 256-bit key, random 24-byte nonce |
| Key from a password | Argon2id: [password-vault.md](password-vault.md) |
| Key from another strong key | HKDF-SHA-256 or SHA-512 (`aws_lc_rs::hkdf`), one label per purpose |
| TLS | `rustls` 0.23 with its default `aws-lc-rs` provider: offers X25519MLKEM768 first |
| Key exchange outside TLS | X25519 **and** ML-KEM-768: [hybrid-kem.md](hybrid-kem.md) |
| Signatures | ML-DSA-65: `aws_lc_rs::signature` |
| Random bytes | `getrandom::fill` |
| Secrets in memory | `secrecy`, `zeroize` |
| Compare MACs or tokens | `aws_lc_rs::constant_time`, or `subtle` |

The RustCrypto crates `ml-kem`, `ml-dsa` and `x-wing` state that they were never independently audited. ML-KEM and ML-DSA are
stable API in `aws-lc-rs`.

## Rules

- Never use a classical key exchange alone. Pure ML-KEM alone is not the default either: hybrid holds if one half breaks.
- One nonce, one message, for each key. Make it random for every encryption.
- Never return or use plaintext before the tag is checked. Give one error for "wrong key" and "changed data".
- Argon2id: at least 19 MiB, 2 passes, 1 lane (OWASP). For a vault, start at 64 MiB, 3 passes, 4 lanes (RFC 9106). Use a
  16-byte random salt.
- A weak master password stays the easiest way in. Ask for a long one.
- Every file starts with a version, an algorithm id and the KDF parameters, and these are authenticated data.
- Encrypt data with a random data key and wrap that key, so a new password does not re-encrypt everything.
- Keep secrets out of `Debug`, logs and errors. Wiping memory is best effort: copies, swap and core dumps remain.

## TLS That Refuses a Classical Exchange

By default `rustls` still falls back to a classical group when the server has no hybrid one. If you run both ends, forbid it:

```rust,crates
use rustls::{ClientConfig, RootCertStore, crypto::aws_lc_rs, version::TLS13};
use std::sync::Arc;

/// Talks only to servers that support the hybrid exchange.
pub fn hybrid_only(roots: RootCertStore) -> Result<ClientConfig, rustls::Error> {
    let mut provider = aws_lc_rs::default_provider();
    provider.kx_groups = vec![aws_lc_rs::kx_group::X25519MLKEM768];
    Ok(ClientConfig::builder_with_provider(Arc::new(provider))
        .with_protocol_versions(&[&TLS13])?
        .with_root_certificates(roots)
        .with_no_client_auth())
}
```

Server certificates are mostly still classical. That matters less for recorded traffic: a signature must be forged during
the connection, not years later.
