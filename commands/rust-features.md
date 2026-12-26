# /rust-features

Get Rust version changelog and new features.

## Usage

```
/rust-features [version]
```

## Parameters

- `version` (optional): Rust version number (e.g., `1.83`, `1.82`). If omitted, fetches the latest stable version.

## Examples

```
/rust-features           # Latest Rust features
/rust-features 1.83      # Rust 1.83 features
/rust-features 1.80      # Rust 1.80 features
```

## Workflow

1. WebFetch `https://releases.rs/docs/<version>/`
2. Extract changelog content
3. Summarize key features for user
