# Observability

**`tracing` is mandatory.** No `println!`, `eprintln!`, `dbg!` or `log` for diagnostics. The output that a CLI user asked for is not
logging: it stays on stdout.

| Part | Crate |
|------|-------|
| Emit spans and events | `tracing` |
| Collect them in the binary | `tracing-subscriber` (features `env-filter`, `json`) |
| Send traces to a collector | `opentelemetry`, `opentelemetry_sdk`, `opentelemetry-otlp` (feature `grpc-tonic`), `tracing-opentelemetry` |

The three `opentelemetry*` crates share a version. `tracing-opentelemetry` is one minor version ahead: 0.34 goes with 0.33.

## Rules

- **A library only emits.** It depends on `tracing` and never installs a subscriber. The binary installs one, once, in `main`.
- Put data in fields, not in the text: `info!(order_id, "order filled")`.
- A span covers a unit of work: a request, a job, an order. Events inside it inherit its fields.
- `#[instrument]` records every argument by default. Use `skip_all` and name the safe ones in `fields(...)`.
- **Secrets never go in fields**: tokens, passwords, keys, personal data. Do not record a whole request or config with `?`.
- In async code use `#[instrument]` or `.instrument(span)`. A guard from `span.enter()` held over `.await` gives wrong traces.
- Record an error once, where it is handled.
- Services write JSON; a CLI writes text to stderr. `fmt` writes to stdout by default, so set `with_writer`.
- `RUST_LOG=info,my_crate=debug` sets the level at run time.
- `init()` also captures records from dependencies that use `log`.

## Example: JSON Log and OTLP Traces

```rust,crates
use opentelemetry::trace::TracerProvider;
use opentelemetry_otlp::{ExporterBuildError, SpanExporter};
use opentelemetry_sdk::{Resource, trace::SdkTracerProvider};
use tracing::{info, instrument, warn};
use tracing_subscriber::{EnvFilter, filter::LevelFilter, prelude::*};

/// Called once, in `main`. Keep the result: it sends the last spans on shutdown.
fn init_telemetry() -> Result<SdkTracerProvider, ExporterBuildError> {
    let provider = SdkTracerProvider::builder()
        .with_resource(Resource::builder().with_service_name("orders").build())
        .with_batch_exporter(SpanExporter::builder().with_tonic().build()?)
        .build();

    tracing_subscriber::registry()
        .with(EnvFilter::builder().with_default_directive(LevelFilter::INFO.into()).from_env_lossy())
        .with(tracing_subscriber::fmt::layer().json().with_writer(std::io::stderr))
        .with(tracing_opentelemetry::layer().with_tracer(provider.tracer("orders")))
        .init();
    Ok(provider)
}

pub struct Payment {
    pub order_id: u64,
    pub card_token: String,
}

#[derive(Debug, thiserror::Error)]
pub enum PaymentError {
    #[error("payment provider refused the card")]
    Refused,
}

/// `skip_all` keeps the token out; `fields` names what may be recorded.
#[instrument(skip_all, fields(order_id = payment.order_id), err)]
async fn charge(payment: &Payment) -> Result<(), PaymentError> {
    if payment.card_token.is_empty() {
        warn!(reason = "empty token", "card not sent");
        return Err(PaymentError::Refused);
    }
    info!("card charged");
    Ok(())
}

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let provider = init_telemetry()?;
    for (order_id, card_token) in [(1, "tok_secret"), (2, "")] {
        let payment = Payment { order_id, card_token: card_token.into() };
        if charge(&payment).await.is_err() {
            warn!(order_id, "order kept open");
        }
    }
    provider.shutdown()?;
    Ok(())
}
```

- The default target is `http://localhost:4317`. `OTEL_EXPORTER_OTLP_ENDPOINT` changes it.
- gRPC needs a Tokio runtime. For HTTP (port 4318) use `.with_http()`.
- Call `shutdown` before exit, or the last batch of spans is lost.
- `err` records the error and marks the span as failed.
