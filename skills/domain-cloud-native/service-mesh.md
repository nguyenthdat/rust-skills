# Service Mesh Design

For Kubernetes projects that run a mesh. A mesh gives encryption between services, access rules by service identity,
traffic metrics, retries and timeouts without code in each service. With only a few services, skip it: it is one more
system to run and upgrade.

**Default: Linkerd.** Each pod gets a small proxy written in Rust. HTTP metrics, balancing per request, retries and
timeouts work in that one proxy.

| | Linkerd | Istio ambient |
|---|---|---|
| Encryption, identity | Proxy in each pod | `ztunnel` on each node, also Rust |
| HTTP routing, retries, per-request balancing | Same proxy | Needs a waypoint proxy (Envoy) |
| Join the mesh | Restart the pods | Label the namespace, no restart |
| Retries | Off until configured | HTTP through a waypoint: 2 by default, mostly for failed connections |
| Releases | The project publishes edge releases; stable ones come from vendors | Stable releases from the project |

Use Istio ambient when you mainly need encryption and identity without a proxy in each pod, when you need its larger
traffic and policy features (such as user token checks), or when you need stable builds from the project itself.

## What the Service Still Does

- **Trace headers.** The proxy sees single requests and cannot link the incoming one to the outgoing ones. Copy
  `traceparent` and `tracestate`, and `x-request-id` with Istio.
- **Deadlines.** Set a timeout on every call, and pass on the time that is left. The caller's timeout must cover all
  retries of the mesh.
- **Retries in one place.** Three tries in the app times three in the mesh is nine. Let the mesh retry, only for
  idempotent calls, and remove the retry layer from the client.
- **No TLS in the app** for calls inside the mesh. The proxy cannot read a connection that the app encrypted, so it
  handles it as plain TCP without HTTP features.
- **Drain on `SIGTERM`** as in `SKILL.md`. Linkerd runs as a native sidecar by default since 2.20, so its proxy stops after
  the service. In older setups the proxy refuses new calls at once, also those the service makes while it drains.
- **Call the Service name**, not pod addresses: Linkerd does not balance or retry for headless services.

## gRPC and HTTP/2

- One HTTP/2 connection carries many calls. Plain Kubernetes, and `ztunnel` without a waypoint, balance connections, so
  all calls can land on one pod. Balance per request (Linkerd, or a waypoint).
- Without that, set `max_connection_age` on the `tonic` server so clients reconnect.
- Set `appProtocol: kubernetes.io/h2c` on the Service port, so Linkerd does not have to detect the protocol.
- `Request::set_timeout` in `tonic` sends the deadline to the server. `Endpoint::timeout` acts only in the client.
- Stop with `serve_with_shutdown`.

## Example: Pass the Trace On

```rust,crates
use axum::{
    Router,
    extract::{Request, State},
    http::{HeaderMap, StatusCode},
    middleware::{self, Next},
    response::Response,
    routing::get,
};
use opentelemetry::global;
use opentelemetry_http::{HeaderExtractor, HeaderInjector};
use opentelemetry_sdk::propagation::TraceContextPropagator;
use std::time::Duration;
use tracing::Instrument;
use tracing_opentelemetry::OpenTelemetrySpanExt;

/// Continues the trace of the caller.
async fn trace_request(request: Request, next: Next) -> Response {
    let parent = global::get_text_map_propagator(|p| p.extract(&HeaderExtractor(request.headers())));
    let span = tracing::info_span!("request", method = %request.method(), path = request.uri().path());
    if let Err(error) = span.set_parent(parent) {
        tracing::debug!(%error, "trace context not attached");
    }
    next.run(request).instrument(span).await
}

fn trace_headers() -> HeaderMap {
    let mut headers = HeaderMap::new();
    let context = tracing::Span::current().context();
    global::get_text_map_propagator(|p| p.inject_context(&context, &mut HeaderInjector(&mut headers)));
    headers
}

/// Plain HTTP and one attempt: the mesh encrypts and retries.
async fn stock(State(client): State<reqwest::Client>) -> Result<String, StatusCode> {
    let failed = |error: reqwest::Error| {
        if error.is_timeout() { StatusCode::GATEWAY_TIMEOUT } else { StatusCode::BAD_GATEWAY }
    };
    let request = client.get("http://inventory.shop.svc.cluster.local/stock").headers(trace_headers());
    let response = request.timeout(Duration::from_secs(2)).send().await.map_err(failed)?;
    response.error_for_status().map_err(failed)?.text().await.map_err(failed)
}

/// Needs the `tracing_opentelemetry` layer from `SKILL.md`. Without the propagator, no header is sent.
pub fn app(client: reqwest::Client) -> Router {
    global::set_text_map_propagator(TraceContextPropagator::new());
    Router::new().route("/stock", get(stock)).layer(middleware::from_fn(trace_request)).with_state(client)
}
```
