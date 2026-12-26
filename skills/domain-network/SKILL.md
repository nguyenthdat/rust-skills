---
name: domain-network
description: "Use when writing network code in Rust: TCP/UDP servers and clients, own protocols, QUIC, TLS, DNS, packets, raw sockets, TUN, userspace TCP/IP. Keywords: socket, TCP, UDP, socket2, hyper, quinn, QUIC, rustls, TLS, hickory, DNS, smoltcp, etherparse, pcap, raw socket, packet, TUN, TAP, framing, codec, backpressure"
disable-model-invocation: true
---

# Network Programming

> **Layer 3: Domain Constraints**. Web APIs: `domain-web`. Proxies: `domain-proxy`.

**Default: `tokio` sockets, with `tokio-util` codecs for the message format.** Do not write a protocol that a crate has.

| Need | Crate |
|------|-------|
| Socket options before bind or connect, raw sockets | `socket2`, then convert to `tokio` |
| Split a TCP stream into messages | `tokio-util` `codec` |
| Low-level HTTP/1 and HTTP/2, client and server | `hyper` 1 with `hyper-util` |
| TLS | `rustls` with `tokio-rustls` |
| QUIC | `quinn` |
| DNS lookups / server | `hickory-resolver` / `hickory-server` |
| Read and build packets | `etherparse` |
| Capture and inject frames | `pcap` (needs libpcap) |
| Virtual interface, VPN | `tun-rs` |
| Own TCP/IP stack | `smoltcp` |

Use `hyper` only to build HTTP tools or libraries: `axum` stays the choice for apps, Pingora for proxies.
`pnet` still works for datalink access, but its last release is from May 2024.

**`smoltcp`** is right when no kernel does TCP/IP for you: bare metal, or userspace TCP over a TUN device. For ordinary
programs use the kernel's sockets: `smoltcp` has no selective acknowledgements or path MTU discovery.

## Example: Server with Limits

```rust,crates
use futures::{SinkExt, StreamExt};
use std::{io, sync::Arc, time::Duration};
use tokio::{
    net::{TcpListener, TcpStream},
    sync::Semaphore,
    time::{error::Elapsed, sleep, timeout},
};
use tokio_util::{codec::LengthDelimitedCodec, sync::CancellationToken, task::TaskTracker};

const MAX_FRAME: usize = 64 * 1024;
const MAX_CONNECTIONS: usize = 1024;
const IDLE: Duration = Duration::from_secs(30);
const WRITE: Duration = Duration::from_secs(10);

#[derive(Debug, thiserror::Error)]
pub enum ConnectionError {
    #[error("connection failed")]
    Io(#[from] io::Error),
    #[error("peer too slow")]
    Timeout(#[from] Elapsed),
}

pub async fn serve(listener: TcpListener, stop: CancellationToken) {
    let slots = Arc::new(Semaphore::new(MAX_CONNECTIONS));
    let connections = TaskTracker::new();
    // Takes a slot before accept, so extra clients wait in the kernel queue.
    let accept = async || (slots.clone().acquire_owned().await, listener.accept().await);
    while let Some(accepted) = stop.run_until_cancelled(accept()).await {
        let (Ok(slot), Ok((stream, peer))) = accepted else {
            // For example, out of file descriptors.
            sleep(Duration::from_millis(100)).await;
            continue;
        };
        let stop = stop.clone();
        connections.spawn(async move {
            if let Err(error) = echo(stream, stop).await {
                tracing::warn!(%peer, ?error, "connection failed");
            }
            drop(slot);
        });
    }
    connections.close();
    let _ = timeout(WRITE, connections.wait()).await;
}

/// Each message has a 4-byte length in front. The next one is read after the answer is written.
async fn echo(stream: TcpStream, stop: CancellationToken) -> Result<(), ConnectionError> {
    let mut frames = LengthDelimitedCodec::builder().max_frame_length(MAX_FRAME).new_framed(stream);
    // Only the read may be cancelled: a cancelled `send` loses its message.
    while let Some(read) = stop.run_until_cancelled(timeout(IDLE, frames.next())).await {
        let Some(frame) = read? else { break };
        timeout(WRITE, frames.send(frame?.freeze())).await??;
    }
    Ok(())
}
```

## Rules

- TCP is a byte stream: one `read` can return half a message or three. `read` returning 0 means the peer closed.
- Check a length from the peer before you allocate for it.
- Put a timeout on connect, read, write and the TLS handshake.
- Use bounded channels only, so a slow peer slows its sender instead of filling memory.
- In `select!`, use only cancel-safe calls: `read` is, `read_exact` and `write_all` are not.
- One UDP `recv` is one datagram, and the rest is lost if the buffer is too small. Datagrams get lost and reordered.
- Encode integers in big-endian, with `to_be_bytes`. Fuzz every parser of outside data.
