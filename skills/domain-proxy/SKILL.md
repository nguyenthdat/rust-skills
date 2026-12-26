---
name: domain-proxy
description: "Use when writing a reverse proxy, load balancer, API gateway or web server like Nginx in Rust. Keywords: Pingora, reverse proxy, proxy server, load balancer, API gateway, Nginx, upstream, downstream, failover, health check, X-Forwarded-For"
disable-model-invocation: true
---

# Reverse Proxy

> **Layer 3: Domain Constraints**

**Default: `pingora`, Cloudflare's proxy framework.** It gives HTTP/1 and HTTP/2, gRPC and WebSocket proxying, connection
reuse, load balancing, failover and restarts without dropped requests. For an API that answers itself, use `axum`
(`domain-web`).

| Part | State in its docs |
|------|-------------------|
| Linux, x86_64 and aarch64 | Main target |
| macOS and other Unix | For development, some features may be missing |
| Windows | Preliminary, best effort by the community |
| TLS: `openssl`, `boringssl`, `s2n` features | Choose one. There is no TLS without a feature |
| TLS: `rustls` feature | Experimental |
| HTTP caching (`cache` feature) | Experimental, its API changes often |

Routing, app config and static files are your code. For own responses, implement
`ServeHttp`.

```rust,crates
// pingora = { version = "0.9", features = ["lb"] }
use async_trait::async_trait;
use pingora::http::RequestHeader;
use pingora::lb::{LoadBalancer, health_check::TcpHealthCheck, selection::RoundRobin};
use pingora::prelude::*;
use std::{sync::Arc, time::Duration};

const ATTEMPTS: usize = 2;

struct Gateway(Arc<LoadBalancer<RoundRobin>>);

#[derive(Default)]
struct RequestState {
    attempts: usize,
}

#[async_trait]
impl ProxyHttp for Gateway {
    type CTX = RequestState;

    fn new_ctx(&self) -> RequestState {
        RequestState::default()
    }

    /// `Ok(true)`: the response was already sent.
    async fn request_filter(&self, session: &mut Session, _: &mut RequestState) -> Result<bool> {
        if session.req_header().uri.path().starts_with("/internal") {
            session.respond_error(404).await?;
            return Ok(true);
        }
        Ok(false)
    }

    async fn upstream_peer(&self, _: &mut Session, _: &mut RequestState) -> Result<Box<HttpPeer>> {
        let backend = self.0.select(b"", 256).ok_or_else(|| Error::new(HTTPStatus(503)))?;
        let mut peer = HttpPeer::new(backend, false, String::new());
        peer.options.connection_timeout = Some(Duration::from_secs(1));
        peer.options.read_timeout = Some(Duration::from_secs(10));
        peer.options.write_timeout = Some(Duration::from_secs(10));
        Ok(Box::new(peer))
    }

    /// Nothing was sent yet, so another upstream is safe for every method.
    fn fail_to_connect(
        &self,
        _: &mut Session,
        _: &HttpPeer,
        state: &mut RequestState,
        mut error: Box<Error>,
    ) -> Box<Error> {
        state.attempts += 1;
        error.set_retry(state.attempts < ATTEMPTS);
        error
    }

    /// Replaces the header from the client, which can be forged.
    async fn upstream_request_filter(
        &self,
        session: &mut Session,
        request: &mut RequestHeader,
        _: &mut RequestState,
    ) -> Result<()> {
        request.remove_header("X-Forwarded-For");
        if let Some(client) = session.client_addr().and_then(|addr| addr.as_inet()) {
            request.insert_header("X-Forwarded-For", client.ip().to_string())?;
        }
        Ok(())
    }
}

fn main() -> Result<()> {
    let mut server = Server::new(Some(Opt::parse_args()))?;
    server.bootstrap();
    let mut upstreams = LoadBalancer::try_from_iter(["127.0.0.1:9001", "127.0.0.1:9002"])
        .or_err(InternalError, "bad upstream address")?;
    upstreams.set_health_check(TcpHealthCheck::new());
    upstreams.health_check_frequency = Some(Duration::from_secs(1));
    let health = background_service("health check", upstreams);
    let mut proxy = http_proxy_service(&server.configuration, Gateway(health.task()));
    proxy.add_tcp("127.0.0.1:6188");
    server.add_service(health);
    server.add_service(proxy);
    server.run_forever()
}
```

## Rules

- After a request was sent, retry only idempotent methods (`error_while_proxy`).
- Set timeouts on every peer.
- Limit request rates with `pingora-limits`, and body size in `request_body_filter`.
- `SIGTERM` stops gracefully but waits 300 s by default. Set `grace_period_seconds` in the config file, below the grace
  period of Kubernetes.
- New version without lost requests: start it with `--upgrade`, then send `SIGQUIT` to the old one.
