# Embedded Scripting

Let users or an AI change behavior without a rebuild.

| Language | Crate | Use when |
|----------|-------|----------|
| **Rhai** | `rhai` (pure Rust) | Default |
| JavaScript | `rquickjs` (QuickJS-NG, C) | Scripts must be JavaScript |
| Python, untrusted or AI-written | `monty-pool` (Pydantic Monty, Rust) | The Python subset is enough |
| Python, your own scripts | `pyo3` embedding CPython | You need the full language or PyPI packages. No sandbox: a script can do all that your process can |

**Monty** has no file, network or environment access except what the host passes in. It has no third-party packages and only
part of the standard library. For untrusted code use `monty-pool`, which runs worker processes: the in-process `monty` crate does
not protect against aborts, memory exhaustion or timeouts. Time and memory have no limit until you set `ResourceLimits`.

## Rules

- Expose a few typed functions and getters, not your internal types. What you do not register, a script cannot reach.
- Set limits before the first script. Test each limit with a script that breaks it.
- An enum crosses the border as a registered type with named constants, not as a string.
- Convert the script's answer to a Rust type at once. A wrong type is an error, not a default.
- Compile once and keep the `AST` when a script runs often.

## Limits

| | Rhai | rquickjs `Runtime` |
|---|------|----------|
| Work | `set_max_operations` | `set_interrupt_handler` |
| Time | `on_progress` | `set_interrupt_handler` |
| Memory | Size of each string, array and map, number of variables. No total | `set_memory_limit` |
| Stack | `set_max_call_levels` | `set_max_stack_size` |

`Engine::new()` in Rhai can `import` files, and has `eval` and `sleep`. No limit stops a Rust function that is
running, and `disable_symbol("sleep")` has no effect, so the example replaces it. For a total memory limit, run scripts in a child process.

```rust,crates
use std::time::{Duration, Instant};

use rhai::{Dynamic, Engine, EvalAltResult, Scope, module_resolvers::DummyModuleResolver};

#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Side {
    Buy,
    Sell,
}

/// What a script may see. Fields are read-only for it.
#[derive(Debug, Clone)]
pub struct Quote {
    price: f64,
    average: f64,
}

#[rhai::export_module]
mod side_module {
    use super::Side;

    pub const BUY: Side = Side::Buy;
    pub const SELL: Side = Side::Sell;
}

#[derive(Debug, thiserror::Error)]
pub enum ScriptError {
    #[error("script used too many operations")]
    TooManyOperations,
    #[error("script ran out of time")]
    TimedOut,
    #[error("script returned {0}, expected a Side or nothing")]
    WrongType(String),
    #[error("script failed: {0}")]
    Failed(Box<EvalAltResult>),
}

impl From<Box<EvalAltResult>> for ScriptError {
    fn from(error: Box<EvalAltResult>) -> Self {
        match *error {
            EvalAltResult::ErrorTooManyOperations(_) => Self::TooManyOperations,
            EvalAltResult::ErrorTerminated(..) => Self::TimedOut,
            _ => Self::Failed(error),
        }
    }
}

fn engine(time_limit: Duration) -> Engine {
    let mut engine = Engine::new();
    engine
        .set_max_operations(100_000)
        .set_max_call_levels(16)
        .set_max_string_size(10_000)
        .set_max_array_size(1_000)
        .set_max_map_size(1_000)
        .set_strict_variables(true)
        .disable_symbol("eval")
        .set_module_resolver(DummyModuleResolver::new())
        .register_type_with_name::<Side>("Side")
        .register_static_module("Side", rhai::exported_module!(side_module).into())
        .register_type_with_name::<Quote>("Quote")
        .register_get("price", |quote: &mut Quote| quote.price)
        .register_get("average", |quote: &mut Quote| quote.average)
        // `sleep` is built in, and no limit interrupts a running function. Replace it.
        .register_fn("sleep", |_: rhai::INT| {})
        .register_fn("sleep", |_: rhai::FLOAT| {});

    let start = Instant::now();
    engine.on_progress(move |_| (start.elapsed() > time_limit).then_some(Dynamic::UNIT));
    engine
}

/// Runs `fn decide(quote)` from the script. `None` means that it returned `()`.
pub fn decide(script: &str, quote: Quote) -> Result<Option<Side>, ScriptError> {
    let engine = engine(Duration::from_millis(50));
    let ast = engine.compile(script).map_err(Box::<EvalAltResult>::from)?;
    let answer: Dynamic = engine.call_fn(&mut Scope::new(), &ast, "decide", (quote,))?;
    if answer.is_unit() {
        return Ok(None);
    }
    let found = answer.type_name().to_owned();
    answer
        .try_cast()
        .map(Some)
        .ok_or(ScriptError::WrongType(found))
}

fn main() -> Result<(), ScriptError> {
    let quote = Quote { price: 80.0, average: 100.0 };
    let side = decide("fn decide(q) { if q.price < q.average * 0.9 { Side::BUY } }", quote)?;
    println!("{side:?}");
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn run(body: &str) -> Result<Option<Side>, ScriptError> {
        decide(&format!("fn decide(q) {{ {body} }}"), Quote { price: 80.0, average: 100.0 })
    }

    #[test]
    fn script_returns_a_typed_side() {
        assert_eq!(run("Side::SELL").unwrap(), Some(Side::Sell));
        assert_eq!(run("if q.price > 90.0 { Side::BUY }").unwrap(), None);
        assert!(matches!(run("42"), Err(ScriptError::WrongType(_))));
    }

    #[test]
    fn script_stays_inside_its_limits() {
        assert!(matches!(run("loop {}"), Err(ScriptError::TooManyOperations)));
        for body in ["let a = [0]; loop { a += a; }", "eval(\"1\")", "q.price = 1.0", "import \"x\" as x;"] {
            assert!(matches!(run(body), Err(ScriptError::Failed(_))), "{body}");
        }
        let start = Instant::now();
        run("sleep(5); sleep(5.0);").unwrap();
        assert!(start.elapsed() < Duration::from_secs(1));
    }
}
```
