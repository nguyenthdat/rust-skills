# ML Development in Rust

Write, train, evaluate and export a model. Running it in production is in `mlops.md`. Checked on 2026-12-26 with Burn 0.22.

| Need | Use |
|------|-----|
| Neural network | `burn`: `flex` feature for CPU in pure Rust, `wgpu` or `cuda` for GPU |
| Training loop with metrics, checkpoints, dashboard | `burn` with the `train` feature (`Learner`) |
| Start from an ONNX model | `burn-onnx`: turns it into Burn code that can be trained further |
| Regression, trees, clustering, SVM, PCA | `linfa` and its `linfa-*` crates |
| Load, join and clean features | `polars` |

## Burn Changed in 0.22

- Types no longer carry a backend: write `Tensor<2>` and `Linear`, not `Tensor<B, 2>` and `Linear<B>`.
- The backend is a value: `Device::flex()`, `Device::wgpu(..)`, `Device::cuda(0)`. The model code stays the same.
- Call `device.autodiff()` before you create the model and the inputs. A missing call now fails at run time.
- Most examples on the web are older. Read the migration page of the Burn Book first.

## Example: Train, Check, Export

`burn` with `flex` and `optim`, `burn-onnx` with `export`.

```rust,crates
use burn::{
    nn::{Linear, LinearConfig, loss::CrossEntropyLossConfig},
    optim::{AdamConfig, GradientsParams},
    prelude::*,
    tensor::{Distribution, activation::relu},
};
use burn_onnx::export::{AxisSpec, InputSpec, OnnxExporter};
use std::error::Error;

const FEATURES: usize = 4;
const CLASSES: usize = 2;
const MIN_ACCURACY: f32 = 0.95;

#[derive(Module, Debug)]
struct Classifier {
    hidden: Linear,
    output: Linear,
}

impl Classifier {
    fn new(device: &Device) -> Self {
        Self {
            hidden: LinearConfig::new(FEATURES, 16).init(device),
            output: LinearConfig::new(16, CLASSES).init(device),
        }
    }

    fn logits(&self, features: Tensor<2>) -> Tensor<2> {
        self.output.forward(relu(self.hidden.forward(features)))
    }
}

/// Stand-in for real data: class 1 when the features add up to more than 0.
fn batch(size: usize, device: &Device) -> (Tensor<2>, Tensor<1, Int>) {
    let features = Tensor::random([size, FEATURES], Distribution::Uniform(-1.0, 1.0), device);
    let labels = features.clone().sum_dim(1).greater_elem(0.0).int().squeeze_dim(1);
    (features, labels)
}

fn main() -> Result<(), Box<dyn Error>> {
    let device = Device::flex();
    device.seed(42);

    // Gradients are recorded only for tensors made on the autodiff device.
    let training = device.clone().autodiff();
    let mut model = Classifier::new(&training);
    let mut optimizer = AdamConfig::new().init();
    let loss_fn = CrossEntropyLossConfig::new().init(&training);
    for step in 0..500 {
        let (features, labels) = batch(64, &training);
        let loss = loss_fn.forward(model.logits(features), labels);
        if step % 100 == 0 {
            println!("step {step}: loss {:.3}", loss.clone().into_scalar::<f32>());
        }
        let grads = GradientsParams::from_grads(loss.backward(), &model);
        model = optimizer.step(1e-2, model, grads);
    }

    // `valid` drops autodiff. Ship only a model that passes on data it has not seen.
    let model = model.valid();
    let (features, labels) = batch(1000, &device);
    let hits = model.logits(features).argmax(1).squeeze_dim(1).equal(labels);
    let accuracy = hits.float().mean().into_scalar::<f32>();
    println!("accuracy {accuracy:.3}");
    if accuracy < MIN_ACCURACY {
        return Err(format!("accuracy {accuracy:.3} is below {MIN_ACCURACY}").into());
    }

    // Two sample inputs of different batch size mark the batch axis as dynamic.
    let sample = |size| Tensor::<2>::zeros([size, FEATURES], &device);
    let axes = [InputSpec::new([AxisSpec::dynamic("batch"), AxisSpec::Static])];
    OnnxExporter::new()
        .export_dynamic(&model, sample(1), sample(2), &axes, Classifier::logits)?
        .save("model.onnx")?;
    Ok(())
}
```

## Hand Over to MLOps

- ONNX export is experimental and knows few operations: it rejected `softmax` here. Export the logits and apply
  softmax in the service. Compare the outputs of Burn and `tract` on the same input before you ship.
- If the export fails, ship weights: `model.into_record().save("model")`, or `SafetensorsStore` for other tools. Weights
  hold no structure, so put the model code in a crate that the trainer and the service share.
- Ship the file with its version and hash, see `mlops.md`. Store the seed, data version and metrics next to it.

## Rules

- Split the data before you compute any statistic. Fit scaling on the training part only.
- Split by time or by user when rows are related, not at random.
- Read the loss as a number only every few steps: on a GPU it waits for the device.
- `linfa` 0.9 uses `ndarray` 0.16 and `polars` 0.55 uses 0.17. Their arrays are different types, so convert through slices.
