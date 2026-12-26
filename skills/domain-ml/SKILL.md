---
name: domain-ml
description: "Use when building ML/AI apps in Rust: writing and training models, running them, MLOps. Keywords: machine learning, ML, AI, tensor, model, inference, neural network, deep learning, training, prediction, burn, candle, tract, ONNX, linfa, ndarray, MLOps, model serving, model registry, drift, 机器学习, 人工智能, 模型推理"
disable-model-invocation: true
---

# Machine Learning

> **Layer 3: Domain Constraints**

| Side | Read |
|------|------|
| Development: write, train, evaluate, export | `development.md` |
| MLOps: ship, serve, watch, retrain | `mlops.md` |

**Default: `burn` to train, `tract` to serve ONNX, `candle` to run a published model.** All three are Rust.

| Need | Crate |
|------|-------|
| Write and train a neural network | `burn` |
| Run an ONNX file | `tract` (not `tract-onnx`, which is internal) |
| Run a known model from Hugging Face (LLM, Whisper, BERT) | `candle-core` with `candle-transformers` |
| Text embeddings, ready made | `fastembed` |
| Classic ML: regression, trees, clustering, SVM | `linfa` |
| Tables and features | `polars`, see `domain-data` |
| Plain arrays | `ndarray` |

Fallback only: `ort` when `tract` lacks an operator, `tch` when the model must stay in PyTorch.

## Pattern: Batching Inference Thread

Inference blocks, so it gets its own thread. The queue is bounded, and requests that wait together run as one batch.
This model takes `[N, 4]` floats.

```rust,crates
use std::{path::Path, thread};
use tokio::sync::{mpsc, oneshot};
use tract::prelude::*;

const FEATURES: usize = 4;
const MAX_BATCH: usize = 32;
const MAX_WAITING: usize = 1024;

#[derive(Debug, thiserror::Error)]
pub enum PredictError {
    #[error("too many requests are waiting")]
    Overloaded,
    #[error("inference failed")]
    Failed,
}

struct Request {
    features: [f32; FEATURES],
    reply: oneshot::Sender<Vec<f32>>,
}

/// Cheap to clone. The thread stops when the last clone is dropped.
#[derive(Clone)]
pub struct Predictor(mpsc::Sender<Request>);

impl Predictor {
    pub fn load(path: &Path) -> anyhow::Result<Self> {
        let model = tract::onnx()?.load(path)?.into_model()?.into_runnable()?;
        run(&model, &[[0.0; FEATURES]])?; // warm up; a wrong input shape fails here

        let (queue, mut waiting) = mpsc::channel::<Request>(MAX_WAITING);
        thread::Builder::new().name("inference".into()).spawn(move || {
            let mut batch = Vec::with_capacity(MAX_BATCH);
            while waiting.blocking_recv_many(&mut batch, MAX_BATCH) > 0 {
                let inputs: Vec<_> = batch.iter().map(|r| r.features).collect();
                match run(&model, &inputs) {
                    Ok(rows) => batch.drain(..).zip(rows).for_each(|(request, row)| {
                        let _ = request.reply.send(row); // the caller may be gone
                    }),
                    Err(error) => {
                        tracing::error!("inference failed: {error:#}");
                        batch.clear(); // callers get PredictError::Failed
                    }
                }
            }
        })?;
        Ok(Self(queue))
    }

    pub async fn predict(&self, features: [f32; FEATURES]) -> Result<Vec<f32>, PredictError> {
        let (reply, row) = oneshot::channel();
        self.0.try_send(Request { features, reply }).map_err(|error| match error {
            mpsc::error::TrySendError::Full(_) => PredictError::Overloaded,
            mpsc::error::TrySendError::Closed(_) => PredictError::Failed,
        })?;
        row.await.map_err(|_| PredictError::Failed)
    }
}

fn run(model: &Runnable, inputs: &[[f32; FEATURES]]) -> anyhow::Result<Vec<Vec<f32>>> {
    let input = Tensor::from_slice(&[inputs.len(), FEATURES], inputs.as_flattened())?;
    let output = model.run([input])?;
    let values = output[0].as_slice::<f32>()?;
    Ok(values.chunks_exact(values.len() / inputs.len()).map(<[f32]>::to_vec).collect())
}
```

## Rules

- Load the model once, at start. Never per request.
- Use the same feature code for training and serving.
- Measure and ship `--release` builds.
