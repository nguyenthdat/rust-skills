---
name: rust-mlops
description: "Rust ML code: check the crate choice, model file format, serving and monitoring against the ML skill."
# TTSR: rust-skills `domain-ml` and its `mlops.md`.
# Condition: a model, tensor or model-hub crate added to Cargo.toml.
condition:
  - '(?m)^[ \t]*(?:burn|candle-core|candle-nn|ort|tract|tract-onnx|burn-onnx|tch|linfa|smartcore|hf-hub|safetensors|tokenizers)[ \t]*='
scope:
  - tool:edit(Cargo.toml)
  - tool:write(Cargo.toml)
trigger: manual # Antigravity only; omp uses `condition`
---

# Rust ML

Read `skill://domain-ml` for the constraints and `skill://domain-ml/mlops.md` for shipping, serving and monitoring (`development.md` for training), if you have not yet.

If the model work is only a small part of the task and the crate was already chosen, move on.
