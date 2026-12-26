# Hybrid Key Exchange for Stored Data

For TLS, `rustls` does this already. Use the code below to send a key to someone's public key, for example to share a
vault. It is X-Wing: X25519 and ML-KEM-768, joined with SHA3-256. X-Wing is still an Internet-Draft (version 11), so put a
version byte in your format.

```rust,crates
use aws_lc_rs::{
    agreement::{self, PrivateKey, UnparsedPublicKey, X25519},
    digest::{Context, Digest, SHA3_256},
    error::Unspecified,
    kem::{Ciphertext, DecapsulationKey, EncapsulationKey, ML_KEM_768},
};
use zeroize::Zeroizing;

const PQ_KEY: usize = 1184;
const PQ_CIPHERTEXT: usize = 1088;

/// The X-Wing combiner: both secrets go in, so both schemes must be broken.
fn combine(pq: &[u8], classical: &[u8], ct_x: &[u8], pk_x: &[u8]) -> Zeroizing<[u8; 32]> {
    let mut hash = Context::new(&SHA3_256);
    for part in [pq, classical, ct_x, pk_x, br"\.//^\"] {
        hash.update(part);
    }
    let digest: Digest = hash.finish();
    let mut key = Zeroizing::new([0; 32]);
    key.copy_from_slice(digest.as_ref());
    key
}

pub struct Recipient { pq: DecapsulationKey, classical: PrivateKey }

impl Recipient {
    pub fn generate() -> Result<Self, Unspecified> {
        Ok(Self { pq: DecapsulationKey::generate(&ML_KEM_768)?, classical: PrivateKey::generate(&X25519)? })
    }

    pub fn public_key(&self) -> Result<Vec<u8>, Unspecified> {
        let pq = self.pq.encapsulation_key()?.key_bytes()?;
        Ok([pq.as_ref(), self.classical.compute_public_key()?.as_ref()].concat())
    }

    pub fn open(&self, message: &[u8]) -> Result<Zeroizing<[u8; 32]>, Unspecified> {
        let (ct_pq, ct_x) = message.split_at_checked(PQ_CIPHERTEXT).ok_or(Unspecified)?;
        let pq = self.pq.decapsulate(Ciphertext::from(ct_pq))?;
        let pk_x = self.classical.compute_public_key()?;
        agreement::agree(&self.classical, UnparsedPublicKey::new(&X25519, ct_x), Unspecified, |x| {
            Ok(combine(pq.as_ref(), x, ct_x, pk_x.as_ref()))
        })
    }
}

/// Returns the message for the recipient and a 32-byte key for XChaCha20-Poly1305.
pub fn send_key(public_key: &[u8]) -> Result<(Vec<u8>, Zeroizing<[u8; 32]>), Unspecified> {
    let (pk_pq, pk_x) = public_key.split_at_checked(PQ_KEY).ok_or(Unspecified)?;
    let (ct_pq, pq) = EncapsulationKey::new(&ML_KEM_768, pk_pq)?.encapsulate()?;
    let ephemeral = PrivateKey::generate(&X25519)?;
    let ct_x = ephemeral.compute_public_key()?;
    let key = agreement::agree(&ephemeral, UnparsedPublicKey::new(&X25519, pk_x), Unspecified, |x| {
        Ok(combine(pq.as_ref(), x, ct_x.as_ref(), pk_x))
    })?;
    Ok(([ct_pq.as_ref(), ct_x.as_ref()].concat(), key))
}
```

- Encrypt the data with the returned key and XChaCha20-Poly1305. A changed message gives another key, not always an error,
  so the failure shows up in the decryption.
- The recipient does not learn who sent it. Sign the message with ML-DSA if that matters.
- Check the public key through a second channel, or an attacker can replace it.
