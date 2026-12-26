# /crate-info

Get information about a Rust crate including latest version, features, and changelog.

## Usage

```
/crate-info <crate> [version]
```

## Parameters

- `crate` (required): Crate name (e.g., `tokio`, `serde`, `axum`)
- `version` (optional): Specific version to look up

## Examples

```
/crate-info tokio           # Latest tokio info
/crate-info axum 0.7        # axum 0.7 features
/crate-info serde           # serde latest features
```

## Workflow

1. Get versions and features from `https://crates.io/api/v1/crates/{crate}` (curl) or https://lib.rs/crates/{crate} (WebFetch)
2. Extract crate information and changelog
3. Summarize for user
