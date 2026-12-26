---
name: domain-cloud-native
description: "Use when building services for Kubernetes or Docker: images, probes, graceful shutdown, operators, telemetry, events, mesh. Keywords: kubernetes, k8s, kube, operator, CRD, docker, Dockerfile, container, bollard, grpc, tonic, microservice, service mesh, Linkerd, Istio, Kafka, Redpanda, Iggy, event-driven, observability, opentelemetry, health check, SIGTERM, 云原生, 微服务, 容器"
disable-model-invocation: true
---

# Cloud Native

> **Layer 3: Domain Constraints**

| Need | Use |
|------|-----|
| HTTP / gRPC service | `axum` (see `domain-web`) / `tonic` |
| Kubernetes API, operators | `kube` with the `runtime` feature, `k8s-openapi` |
| Docker or Podman API | `bollard` |
| Traces and metrics | `tracing`, `tracing-opentelemetry`, `opentelemetry-otlp` |
| Config | `std::env`; the `config` crate for files plus env |
| Events between services | `events.md` |
| Service mesh | `service-mesh.md` |

## Service

Keep state outside the pod. On `SIGTERM`, first turn unready while still serving, because
load balancers learn about the stop late. Then drain, then flush traces.

```rust,crates
use axum::{Router, extract::State, http::StatusCode, routing::get};
use opentelemetry::trace::TracerProvider as _;
use opentelemetry_sdk::trace::SdkTracerProvider;
use std::{env, error::Error, time::Duration};
use tokio::{net::TcpListener, signal::unix::{SignalKind, signal}, sync::watch, time::sleep};
use tracing_subscriber::{EnvFilter, layer::SubscriberExt, util::SubscriberInitExt};

type BoxError = Box<dyn Error + Send + Sync>;
const UNREADY: Duration = Duration::from_secs(5);
const DRAIN: Duration = Duration::from_secs(20);

#[tokio::main]
async fn main() -> Result<(), BoxError> {
    let addr = env::var("LISTEN_ADDR").unwrap_or("0.0.0.0:8080".into());
    let traces = init_tracing()?;
    let (stop, stopping) = watch::channel(false);
    let app = Router::new()
        .route("/health", get(StatusCode::OK))
        .route("/ready", get(ready))
        .with_state(stopping.clone());

    let mut sigterm = signal(SignalKind::terminate())?;
    let server = axum::serve(TcpListener::bind(addr).await?, app).with_graceful_shutdown(async move {
        tokio::select! { _ = sigterm.recv() => {}, _ = tokio::signal::ctrl_c() => {} }
        stop.send_replace(true);
        sleep(UNREADY).await;
    });
    let mut deadline = stopping;
    tokio::select! {
        result = server.into_future() => result?,
        _ = async { let _ = deadline.wait_for(|stop| *stop).await; sleep(UNREADY + DRAIN).await } => {}
    }
    tokio::task::spawn_blocking(move || traces.shutdown()).await??;
    Ok(())
}

/// Add a cheap check of what every request needs, such as the database pool.
async fn ready(State(stopping): State<watch::Receiver<bool>>) -> StatusCode {
    if *stopping.borrow() { StatusCode::SERVICE_UNAVAILABLE } else { StatusCode::OK }
}

/// Reads `OTEL_EXPORTER_OTLP_ENDPOINT`, `OTEL_SERVICE_NAME` and `RUST_LOG`.
fn init_tracing() -> Result<SdkTracerProvider, BoxError> {
    let exporter = opentelemetry_otlp::SpanExporter::builder().with_http().build()?;
    let provider = SdkTracerProvider::builder().with_batch_exporter(exporter).build();
    tracing_subscriber::registry()
        .with(EnvFilter::from_default_env())
        .with(tracing_subscriber::fmt::layer().json())
        .with(tracing_opentelemetry::layer().with_tracer(provider.tracer("service")))
        .try_init()?;
    Ok(provider)
}
```

- `/health` must not check dependencies: a database outage would restart every pod.
- The pod's grace period (30 s by default) must be longer than unready plus drain.

## Image

```dockerfile
FROM rust:1-trixie AS build
WORKDIR /src
COPY . .
RUN --mount=type=cache,target=/usr/local/cargo/registry --mount=type=cache,id=service,target=/src/target \
    cargo build --release --locked && cp target/release/service /service

FROM gcr.io/distroless/cc-debian13:nonroot
COPY --from=build /service /service
ENTRYPOINT ["/service"]
```

- Use the array form of `ENTRYPOINT`, or a shell receives `SIGTERM` instead of the service.
- Use the same Debian release in both stages (glibc). Put `target` and `.git` in `.dockerignore`.

## Operators

- `reconcile` gets the object, not the reason. Compare the whole state each time, and make it safe to repeat.
- Write with `Patch::Apply`. Set `controller_owner_ref` on children and watch them with `.owns()`.
- Use a finalizer only to clean up things outside the cluster.
- End with `Controller::shutdown_on_signal`.
