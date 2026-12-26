# Password Vault File

The master password makes a password key with Argon2id. That key only wraps a random data key. The data key encrypts the
vault. No public key is involved, so there is nothing here for Shor's algorithm to break.

```text
magic, version, suite | m, t, p | salt | nonce, wrapped data key | nonce, encrypted vault
'------ authenticated by the wrap ------'
```

- A password change makes a new salt and wraps the same data key again. The vault body stays as it is.
- If the old password leaked, that is not enough: whoever has an old file can get the data key. Make a new vault with a
  new data key and re-encrypt.
- The header of an unknown file is input from an attacker. Check the limits before running Argon2.
- Authentication does not show that a file is old. If a server stores the vault, keep a version counter on the client to
  notice a rollback.
- Benchmark `KDF` on your slowest device and raise it as far as users accept. Keep the accepted range compatible with old files.

```rust,crates
// argon2 0.6 and chacha20poly1305 0.11, both with the `zeroize` feature
use argon2::{Algorithm, Argon2, Params, Version};
use chacha20poly1305::{
    KeyInit, XChaCha20Poly1305, XNonce,
    aead::{Aead, Payload},
};
use secrecy::{ExposeSecret, ExposeSecretMut, SecretBox, SecretString};
use zeroize::Zeroizing;

/// File magic, format version 1, suite 1 = Argon2id v1.3 + XChaCha20-Poly1305.
const PREFIX: [u8; 6] = *b"VLT\0\x01\x01";
/// RFC 9106, second recommended option: 64 MiB, 3 passes, 4 lanes.
const KDF: Kdf = Kdf { m_kib: 64 * 1024, t: 3, p: 4 };

const SALT: usize = 16;
const NONCE: usize = 24;
/// Prefix, Argon2 parameters, salt.
const AAD: usize = PREFIX.len() + 12 + SALT;
/// Header: the fields above, then the nonce and the wrapped 32-byte data key.
const HEADER: usize = AAD + NONCE + 32 + 16;

#[derive(Debug, PartialEq, Eq, thiserror::Error)]
pub enum VaultError {
    #[error("not a vault file, or a version this program does not know")]
    Format,
    #[error("wrong password or damaged file")]
    Open,
    #[error("password hashing failed")]
    Kdf,
    #[error("encryption failed")]
    Seal,
    #[error("no random numbers from the system")]
    Random(#[from] getrandom::Error),
}

#[derive(Clone, Copy)]
struct Kdf { m_kib: u32, t: u32, p: u32 }

impl Kdf {
    fn to_bytes(self) -> [u8; 12] {
        let mut out = [0; 12];
        out[..4].copy_from_slice(&self.m_kib.to_be_bytes());
        out[4..8].copy_from_slice(&self.t.to_be_bytes());
        out[8..].copy_from_slice(&self.p.to_be_bytes());
        out
    }

    /// The file is not trusted yet: refuse weak values and values that would exhaust memory.
    fn from_bytes(b: &[u8; 12]) -> Result<Self, VaultError> {
        let word = |i: usize| u32::from_be_bytes([b[i], b[i + 1], b[i + 2], b[i + 3]]);
        let kdf = Self { m_kib: word(0), t: word(4), p: word(8) };
        let ok = (19 * 1024..=1024 * 1024).contains(&kdf.m_kib)
            && (2..=16).contains(&kdf.t)
            && (1..=16).contains(&kdf.p);
        ok.then_some(kdf).ok_or(VaultError::Format)
    }

    fn derive(self, password: &SecretString, salt: &[u8]) -> Result<SecretBox<[u8; 32]>, VaultError> {
        let params = Params::new(self.m_kib, self.t, self.p, Some(32)).map_err(|_| VaultError::Kdf)?;
        let argon = Argon2::new(Algorithm::Argon2id, Version::V0x13, params);
        let mut key = SecretBox::new(Box::new([0; 32]));
        argon
            .hash_password_into(password.expose_secret().as_bytes(), salt, key.expose_secret_mut())
            .map_err(|_| VaultError::Kdf)?;
        Ok(key)
    }
}

fn random<const N: usize>() -> Result<[u8; N], VaultError> {
    let mut out = [0; N];
    getrandom::fill(&mut out)?;
    Ok(out)
}

/// Returns nonce || ciphertext || tag. Every call takes a fresh random nonce.
fn seal(key: &SecretBox<[u8; 32]>, msg: &[u8], aad: &[u8]) -> Result<Vec<u8>, VaultError> {
    let nonce: [u8; NONCE] = random()?;
    let sealed = XChaCha20Poly1305::new(key.expose_secret().into())
        .encrypt(&XNonce::from(nonce), Payload { msg, aad })
        .map_err(|_| VaultError::Seal)?;
    Ok([nonce.as_slice(), &sealed].concat())
}

fn unseal(key: &SecretBox<[u8; 32]>, data: &[u8], aad: &[u8]) -> Result<Zeroizing<Vec<u8>>, VaultError> {
    let (nonce, msg) = data.split_first_chunk::<NONCE>().ok_or(VaultError::Format)?;
    XChaCha20Poly1305::new(key.expose_secret().into())
        .decrypt(&XNonce::from(*nonce), Payload { msg, aad })
        .map(Zeroizing::new)
        .map_err(|_| VaultError::Open)
}

/// The password key wraps the data key. The parameters and salt are its authenticated data.
fn wrap(password: &SecretString, data_key: &SecretBox<[u8; 32]>) -> Result<Vec<u8>, VaultError> {
    let salt: [u8; SALT] = random()?;
    let mut header = [PREFIX.as_slice(), &KDF.to_bytes(), &salt].concat();
    let wrapped = seal(&KDF.derive(password, &salt)?, data_key.expose_secret(), &header)?;
    header.extend(wrapped);
    Ok(header)
}

/// An open vault. The data key is wiped from memory on drop.
pub struct Vault {
    header: Vec<u8>,
    data_key: SecretBox<[u8; 32]>,
}

impl Vault {
    pub fn create(password: &SecretString) -> Result<Self, VaultError> {
        let mut data_key = SecretBox::new(Box::new([0; 32]));
        getrandom::fill(data_key.expose_secret_mut())?;
        Ok(Self { header: wrap(password, &data_key)?, data_key })
    }

    pub fn open(password: &SecretString, file: &[u8]) -> Result<(Self, Zeroizing<Vec<u8>>), VaultError> {
        let (header, body) = file.split_at_checked(HEADER).ok_or(VaultError::Format)?;
        let (aad, wrapped) = header.split_at(AAD);
        let rest = aad.strip_prefix(&PREFIX).ok_or(VaultError::Format)?;
        let (kdf, salt) = rest.split_first_chunk().ok_or(VaultError::Format)?;

        let password_key = Kdf::from_bytes(kdf)?.derive(password, salt)?;
        let key = unseal(&password_key, wrapped, aad)?;
        let mut data_key = SecretBox::new(Box::new([0; 32]));
        data_key.expose_secret_mut().copy_from_slice(&key);

        let plain = unseal(&data_key, body, &PREFIX)?;
        Ok((Self { header: header.to_vec(), data_key }, plain))
    }

    /// The whole file. Write it to a temporary file, sync, then rename over the old one.
    pub fn save(&self, plain: &[u8]) -> Result<Vec<u8>, VaultError> {
        let body = seal(&self.data_key, plain, &PREFIX)?;
        Ok([self.header.as_slice(), &body].concat())
    }

    /// New salt, new password key, same data key: an existing body stays valid under the new header.
    pub fn change_password(&mut self, new: &SecretString) -> Result<&[u8], VaultError> {
        self.header = wrap(new, &self.data_key)?;
        Ok(&self.header)
    }
}
```

Tests to keep: a wrong password fails, every single changed byte of the file fails, two saves of the same text have different
nonces, and after `change_password` the old body opens with the new password only.
