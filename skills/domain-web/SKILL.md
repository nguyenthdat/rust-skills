---
name: domain-web
description: "Use when building web services. Keywords: web server, HTTP, REST API, GraphQL, WebSocket, axum, actix, warp, rocket, tower, hyper, reqwest, wreq, TLS fingerprint, middleware, router, handler, extractor, state management, authentication, authorization, RBAC, ABAC, access control, JWT, session, cookie, CORS, rate limiting, WebAssembly, wasm, Leptos, web 开发, HTTP 服务, API 设计, 中间件, 路由"
globs: ["**/Cargo.toml"]
disable-model-invocation: true
---

# Web Domain

> **Layer 3: Domain Constraints**

**Default: `axum`** with `tower-http` layers on `tokio`. Use `actix-web` in a project that already has it.

| Need | Crate |
|------|-------|
| HTTP server | `axum` |
| Timeouts, CORS, compression, tracing | `tower-http` |
| HTTP client | `reqwest` for ordinary requests |
| HTTP client that must look like a browser in TLS and HTTP/2 | `wreq` with a `wreq-util` profile |
| Public or browser API | JSON: `serde_json` |
| Service to service | Cap'n Proto, then Protobuf: see `../design-ecosystem/serialization.md` |
| Database | `sqlx`; `sea-query` when a query is built at run time; no ORM: see `../design-ecosystem/database.md` |
| Sessions / JWT | `tower-sessions` / `jsonwebtoken` |
| Who may do what | [access-control.md](access-control.md) |
| Rust in the browser | [wasm.md](wasm.md) |

## Rules

- A handler must not block. Send CPU work and blocking calls to `tokio::task::spawn_blocking`.
- Shared state is `Clone + Send + Sync`. A pool or client is already shared inside: clone it, no extra `Arc`.
- Turn input into checked types at the edge. Reject unknown fields.
- One error type implements `IntoResponse`. Log the cause, send the client a short message.
- Set a timeout on the server and on every outgoing request. `reqwest` has none by default.

```rust,crates
use axum::{Json, Router, extract::State, http::StatusCode, response::{IntoResponse, Response}, routing::post};
use serde::{Deserialize, Serialize};
use sqlx::PgPool;
use std::time::Duration;
use tower_http::{timeout::TimeoutLayer, trace::TraceLayer};

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct NewNote { title: String }

#[derive(Serialize, sqlx::FromRow)]
struct Note { id: i64, title: String }

#[derive(Debug, thiserror::Error)]
enum ApiError {
    #[error("title must have 1 to 200 bytes")]
    BadTitle,
    #[error("internal error")]
    Database(#[from] sqlx::Error),
}

impl IntoResponse for ApiError {
    fn into_response(self) -> Response {
        let status = match &self {
            Self::BadTitle => StatusCode::UNPROCESSABLE_ENTITY,
            Self::Database(source) => {
                tracing::error!(%source, "database");
                StatusCode::INTERNAL_SERVER_ERROR
            }
        };
        (status, Json(serde_json::json!({ "error": self.to_string() }))).into_response()
    }
}

async fn create(State(db): State<PgPool>, Json(new): Json<NewNote>) -> Result<(StatusCode, Json<Note>), ApiError> {
    if !(1..=200).contains(&new.title.len()) {
        return Err(ApiError::BadTitle);
    }
    let insert = sqlx::query_as("INSERT INTO notes (title) VALUES ($1) RETURNING id, title");
    Ok((StatusCode::CREATED, Json(insert.bind(new.title).fetch_one(&db).await?)))
}

pub fn app(db: PgPool) -> Router {
    Router::new()
        .route("/notes", post(create))
        .layer(TimeoutLayer::with_status_code(StatusCode::REQUEST_TIMEOUT, Duration::from_secs(10)))
        .layer(TraceLayer::new_for_http())
        .with_state(db)
}
```

## `wreq`

`wreq` is a fork of `reqwest` on BoringSSL. `Client::builder().emulation(wreq_util::Emulation::Chrome147)` selects a
profile; there are Chrome, Edge, Firefox, Safari, Opera and OkHttp ones. Building BoringSSL needs CMake and a C/C++
compiler.

Its symbols clash with `openssl-sys`. Best: keep `openssl-sys` out of the program by using rustls features elsewhere.
Otherwise, on Linux and Android, enable `prefix-symbols`; if linking still fails, give `openssl` its `vendored` feature.
