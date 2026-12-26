# Async Traps and Errors

| Trap | What happens | Do |
|------|--------------|----|
| Blocking call or long computation in a task | The thread's other tasks stand still | `tokio::task::spawn_blocking`; `rayon` for heavy computing |
| `std` `MutexGuard` held over `.await` | Future is not `Send`, or a deadlock | End the guard's scope first. `tokio::sync::Mutex` only if the lock must stay held |
| `select!` in a loop | The losing future is dropped, with the data it already read | Use cancel-safe calls (`recv`, `read`), or keep one pinned future as below. Not safe: `read_exact`, `write_all` |
| `timeout` | Drops the future in the middle | Same rule. For a write, the result is unknown: make it safe to repeat |
| `JoinHandle` dropped | The task keeps running, and its error or panic is lost | `JoinSet`, or await the handle |
| Future created but not awaited | Nothing runs | Await it |
| `.await` one after the other in a loop | No concurrency | `JoinSet`, or `buffer_unordered(n)` |
| `spawn` per item, unbounded channel | Memory grows without limit | A limit as below, bounded channels |
| `spawn_blocking` aborted | A closure that has started runs on | Give it a flag to check |
| Cleanup that needs `.await` in `Drop` | Not possible | An explicit `close().await` |

## Errors

- A spawned task has two errors: `JoinError` (panic or abort) and its own. `finished??` handles both.
- An error that leaves a task must be `Send + Sync + 'static`: `Box<dyn Error + Send + Sync>`, not `Box<dyn Error>`.
- `try_join!` returns on the first error and drops the other futures. With `join!` all finish, and you check each result.
- Library: a `thiserror` enum. Application: `anyhow`, with `.context()` that says what was tried.
- Say which item failed: put the path or id into the error.
- Log an error once, where it is handled, not at each level. Retry in one place: `design-domain-error`.

```rust,crates
use std::{io, path::PathBuf, pin::pin, time::Duration};
use tokio::{
    task::{JoinError, JoinSet},
    time::{error::Elapsed, interval, timeout},
};

const LIMIT: usize = 8;
const READ: Duration = Duration::from_secs(5);

#[derive(Debug, thiserror::Error)]
pub enum LoadError {
    #[error("reading {path} took too long")]
    Timeout { path: PathBuf, source: Elapsed },
    #[error("cannot read {path}")]
    Read { path: PathBuf, source: io::Error },
    /// The task panicked or was aborted.
    #[error("load task failed")]
    Task(#[from] JoinError),
}

async fn load(path: PathBuf) -> Result<String, LoadError> {
    match timeout(READ, tokio::fs::read_to_string(&path)).await {
        Ok(Ok(text)) => Ok(text),
        Ok(Err(source)) => Err(LoadError::Read { path, source }),
        Err(source) => Err(LoadError::Timeout { path, source }),
    }
}

/// At most `LIMIT` files at a time. On the first error the set is dropped, which aborts the others.
pub async fn load_all(paths: Vec<PathBuf>) -> Result<Vec<String>, LoadError> {
    let mut paths = paths.into_iter();
    let mut tasks: JoinSet<_> = paths.by_ref().take(LIMIT).map(load).collect();
    let mut texts = Vec::new();
    while let Some(finished) = tasks.join_next().await {
        // Outer error: the task. Inner error: the work.
        texts.push(finished??);
        if let Some(path) = paths.next() {
            tasks.spawn(load(path));
        }
    }
    Ok(texts)
}

/// `&mut save` keeps one future across the loop. `save()` inside `select!` would start again on every tick.
pub async fn with_progress(save: impl Future<Output = io::Result<()>>) -> io::Result<()> {
    let mut save = pin!(save);
    let mut tick = interval(Duration::from_secs(1));
    loop {
        tokio::select! {
            saved = &mut save => return saved,
            _ = tick.tick() => tracing::info!("still saving"),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[tokio::test]
    async fn loads_all_or_names_the_bad_file() {
        let good = PathBuf::from("Cargo.toml");
        assert_eq!(load_all(vec![good.clone(); 20]).await.unwrap().len(), 20);
        let error = load_all(vec![good, "missing".into()]).await.unwrap_err();
        assert!(matches!(error, LoadError::Read { path, .. } if path.as_os_str() == "missing"));
    }

    #[tokio::test(start_paused = true)]
    async fn save_is_not_restarted() {
        let save = async {
            tokio::time::sleep(Duration::from_secs(3)).await;
            Ok(())
        };
        let start = tokio::time::Instant::now();
        with_progress(save).await.unwrap();
        assert_eq!(start.elapsed().as_secs(), 3);
    }
}
```

`#[tokio::test(start_paused = true)]` (feature `test-util`) makes timers run at once.
Stop a service: `../design-patterns/structure.md`.
