# MLOps in Rust

Running a model in production: ship, serve, watch, retrain. Crate choice and the inference thread are in
`SKILL.md`, training is in `development.md`. Versions checked on 2026-12-26.

| Stage | Use | Note |
|-------|-----|------|
| Data pipeline | `polars`, `datafusion`, `arrow` | Same feature code for training and serving |
| Training | `burn`, or Python | Export to ONNX, or safetensors when the export fails |
| Experiment tracking | MLflow over its REST API | The `mlflow_rs` crate has had no release since 2024 |
| Model files | `safetensors`, `hf-hub` 1.0 | Pin the revision, never "latest" |
| Serving | `tract`, or `ort` (still 2.0 release candidates) | Behind an axum service, see `domain-web` |
| Monitoring | `metrics` or `opentelemetry` | Latency, errors, and score distribution for drift |
| Deployment | Container and rollout | See `domain-cloud-native` |

## Rules

- Ship each model with a manifest: version and hash. Refuse a file that does not match.
- Label every prediction metric with the model version, so two versions can be compared and rolled back.
- Load and warm up the model before the service reports ready.
- Gate a new model on a fixed evaluation set in CI.

## Pattern: Checked Model, Observed Prediction

```rust,crates
use sha2::{Digest, Sha256};
use std::{fs, io, path::Path, time::Instant};

/// Written next to the model at training time and shipped with it.
pub struct ModelManifest {
    pub version: String,
    pub sha256: [u8; 32],
}

#[derive(Debug, thiserror::Error)]
pub enum ModelError {
    #[error("cannot read model")]
    Read(#[from] io::Error),
    #[error("model file does not match its manifest")]
    HashMismatch,
}

/// Refuse a model that is not the one that was evaluated.
pub fn load_model(path: &Path, manifest: &ModelManifest) -> Result<Vec<u8>, ModelError> {
    let bytes = fs::read(path)?;
    if Sha256::digest(&bytes)[..] != manifest.sha256 {
        return Err(ModelError::HashMismatch);
    }
    Ok(bytes)
}

/// Every prediction reports latency and score under the model version.
pub fn observed(manifest: &ModelManifest, predict: impl FnOnce() -> f32) -> f32 {
    let start = Instant::now();
    let score = predict();
    let version = manifest.version.clone();
    metrics::histogram!("predict_seconds", "model" => version.clone()).record(start.elapsed());
    metrics::histogram!("predict_score", "model" => version).record(score);
    score
}
```
