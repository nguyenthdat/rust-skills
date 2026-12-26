---
name: domain-fintech
description: "Use when building fintech or trading apps. Keywords: fintech, trading, decimal, currency, financial, money, transaction, ledger, payment, exchange rate, precision, rounding, accounting, quant, quantitative trading, algorithmic trading, backtest, strategy, order book, market making, NautilusTrader, 金融, 交易系统, 货币, 支付, 量化"
disable-model-invocation: true
---

# FinTech

> **Layer 3: Domain Constraints**. Trading strategies, backtests and live engines: see `quant.md`.

**Default: `rust_decimal` 1.x for money.** `cargo add rust_decimal` gives the stable line, kept in the `v1` branch. The
main branch and its README show `2.0.0-alpha.0`, which is unstable: do not copy that version.

## Decimal or f64

| Value | Type |
|-------|------|
| Price, quantity, balance, fee, realized PnL | `Decimal`, or integer ticks and lots |
| Ledger amount in one currency | `Decimal`, or integer minor units |
| Indicator, statistic, volatility, model feature, research | `f64` |

Convert in one place: the order boundary. A signal may be `f64`. Before it becomes an order, turn it into `Decimal` and
round it to the tick size and lot size, with a direction you chose. Never let an `f64` flow back into a balance.

```rust,crates
use rust_decimal::{Decimal, prelude::FromPrimitive};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Buy,
    Sell,
}

#[derive(Debug, PartialEq, Eq, thiserror::Error)]
pub enum OrderError {
    #[error("value is not finite or does not fit a decimal")]
    NotDecimal,
    #[error("tick and lot size must be positive")]
    BadIncrement,
    #[error("price or quantity rounds to zero or less")]
    TooSmall,
}

#[derive(Debug, PartialEq, Eq)]
pub struct Limit {
    pub price: Decimal,
    pub quantity: Decimal,
}

/// Rounds to the exchange grid, never to a worse price or a larger size than asked for.
pub fn to_limit(side: Side, price: f64, quantity: f64, tick: Decimal, lot: Decimal) -> Result<Limit, OrderError> {
    if tick <= Decimal::ZERO || lot <= Decimal::ZERO {
        return Err(OrderError::BadIncrement);
    }
    let decimal = |value| Decimal::from_f64(value).ok_or(OrderError::NotDecimal);
    let steps = |value: Decimal, step| value.checked_div(step).ok_or(OrderError::NotDecimal);

    let ticks = steps(decimal(price)?, tick)?;
    let ticks = match side {
        Side::Buy => ticks.floor(),
        Side::Sell => ticks.ceil(),
    };
    let limit = Limit { price: ticks * tick, quantity: steps(decimal(quantity)?, lot)?.floor() * lot };
    if limit.price <= Decimal::ZERO || limit.quantity <= Decimal::ZERO {
        return Err(OrderError::TooSmall);
    }
    Ok(limit)
}
```

## Rules

- Give every amount a currency. Adding two currencies is an error, not a number.
- Use `checked_add`, `checked_sub`, `checked_mul`: the plain operators panic on overflow.
- Name the rounding rule with `round_dp_with_strategy`. `round_dp` rounds half to even.
- When you split an amount, assign the remainder, so the parts add up to the whole.
- Ledger entries are immutable and double-entry: debits equal credits. Correct with a new entry, never an update.
- Every payment or order request carries an idempotency key. A retry must not move money twice.
- Write the entry and its balance change in one database transaction.
- Log who, what and when for each change, with a trace id.

## Crates

| Need | Crate |
|------|-------|
| Money | `rust_decimal`, feature `macros` for `dec!` |
| Date and time | `chrono` or `time`, stored in UTC |
| Ids | `uuid` |
| Serialization | Cap'n Proto (`capnp`), then Protobuf (`prost`), then JSON |
| Money in JSON | A string: `rust_decimal` with `serde-with-str` |

Model amounts as value objects with `design-domain`, errors with `design-domain-error`.
