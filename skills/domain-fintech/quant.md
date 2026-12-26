# Quantitative Trading in Rust

Engine, backtest and live trading without Python. For money types and rounding, see `SKILL.md`. Versions checked on
2026-12-26.

**Default: NautilusTrader, through its Rust crates.** One event-driven engine for backtest and live, with risk checks,
simulated venues and exchange adapters.

| Need | Use | State |
|------|-----|-------|
| Full system: research to live | `nautilus-*` crates | 0.71, v2 is a release candidate |
| Order-book backtest with latency and queue position | `hftbacktest` | 0.9, live bot is Rust-only |
| Pricing, stochastic processes, statistics | `RustQuant` | 0.3 from 2024, research only |

## NautilusTrader

- Pin the exact version and move all crates together: `nautilus-model = "=0.71.0"`. Any release can break the API, and
  one comes about every two weeks. It needs a very recent Rust compiler.
- The project does not recommend release candidates for real capital. Stay on paper until 2.0.
- `nautilus-backtest` runs history, `nautilus-live` runs `LiveNode`. The strategy code is the same.
- One adapter crate per venue, such as `nautilus-binance`, `nautilus-okx`, `nautilus-interactive-brokers`.
- `Price` and `Quantity` are fixed-point with 9 decimals. Add `high-precision` to `nautilus-model` for 16.

## hftbacktest and RustQuant

`hftbacktest` replays full order-book and trade data. Live trading goes through a separate `connector` process. Its
README says Binance Futures was tested on the testnet, and Bybit is under development.

`RustQuant` is a free-time project and its README advises against trading with it. Check its numbers against a second
source.

## Design of a Quant System

`market data -> strategy -> risk -> execution -> fills -> portfolio`

- One event path for backtest, paper and live. Only the data source and the venue differ.
- No look-ahead: a decision sees only data that had arrived by then. Stamp a bar at its close.
- Model fees, slippage and latency from the first backtest.
- Every order passes risk: size, notional, rate, price band. The strategy cannot skip it.
- The kill switch sits in risk, not in the strategy. It stops new orders and still allows cancels.
- Do not send again while an order is unanswered. A timeout means unknown, not rejected.
- Create the client order id before sending, and reuse it on a retry.
- After a reconnect, fetch orders, fills and positions from the venue and reconcile before trading.
- Take time from an injected clock and seed every random number. Record events, so a live day can be replayed.

## Example: Strategy, Costs, Kill Switch

A backtest on synthetic quotes. Needs `nautilus-model` with the `test-support` feature, for the sample instrument.

```rust,crates
use std::collections::VecDeque;

use nautilus_backtest::{
    config::{BacktestEngineConfig, SimulatedVenueConfig},
    engine::BacktestEngine,
    result::CanonicalBacktestResult,
};
use nautilus_common::actor::DataActor;
use nautilus_core::DurationNanos;
use nautilus_execution::models::{
    fee::{FeeModelAny, MakerTakerFeeModel},
    fill::{DefaultFillModel, FillModelHandle},
    latency::{LatencyModelHandle, StaticLatencyModel},
};
use nautilus_model::{
    data::{Data, QuoteTick},
    enums::{AccountType, BookType, OmsType, OrderSide, TradingState},
    identifiers::{InstrumentId, Venue},
    instruments::{Instrument, InstrumentAny, stubs::audusd_sim},
    types::{Money, Quantity},
};
use nautilus_trading::{
    nautilus_strategy,
    strategy::{Strategy, StrategyConfig, StrategyCore},
};
use rust_decimal::Decimal;

const WINDOW: usize = 20;

/// Long while the price is above its moving average, otherwise flat.
#[derive(Debug)]
struct Trend {
    core: StrategyCore,
    instrument: InstrumentId,
    size: Quantity,
    mids: VecDeque<f64>,
}

nautilus_strategy!(Trend);

impl DataActor for Trend {
    fn on_start(&mut self) -> anyhow::Result<()> {
        self.subscribe_quotes(self.instrument, None, None);
        Ok(())
    }

    fn on_quote(&mut self, quote: &QuoteTick) -> anyhow::Result<()> {
        // The signal is f64. Order prices and sizes stay fixed-point.
        let mid = (quote.bid_price.as_f64() + quote.ask_price.as_f64()) / 2.0;
        self.mids.push_back(mid);
        if self.mids.len() <= WINDOW {
            return Ok(());
        }
        self.mids.pop_front();
        let above = mid > self.mids.iter().sum::<f64>() / WINDOW as f64;

        // The position is out of date until the last order is answered.
        let (id, size) = (self.instrument, self.size);
        if self.cache().orders_inflight_count(None, Some(&id), None, None, None) > 0 {
            return Ok(());
        }
        let side = match (above, self.portfolio().is_net_long(&id)) {
            (true, false) => OrderSide::Buy,
            (false, true) => OrderSide::Sell,
            _ => return Ok(()),
        };
        let order = self.order().market(id, side, size, None, None, None, None, None, None, None);
        self.submit_order(order, None, None, None)
    }
}

fn synthetic_quotes(instrument: &InstrumentAny) -> anyhow::Result<Vec<Data>> {
    let size = Quantity::from("1000000");
    (0..2_000u64)
        .map(|second| {
            let mid = 0.65 + 0.01 * (second as f64 / 100.0).sin();
            let bid = instrument.try_make_price(mid - 0.00005)?;
            let ask = instrument.try_make_price(mid + 0.00005)?;
            let time = (second * 1_000_000_000).into();
            Ok(Data::Quote(QuoteTick::new(instrument.id(), bid, ask, size, size, time, time)))
        })
        .collect()
}

fn backtest(state: TradingState) -> anyhow::Result<(usize, CanonicalBacktestResult)> {
    let instrument = InstrumentAny::CurrencyPair(audusd_sim());
    let fee = Decimal::new(2, 5);
    let zero = DurationNanos::default();

    let mut engine = BacktestEngine::new(BacktestEngineConfig { bypass_logging: true, ..Default::default() })?;
    engine.add_venue(
        SimulatedVenueConfig::builder()
            .venue(Venue::from("SIM"))
            .oms_type(OmsType::Netting)
            .account_type(AccountType::Margin)
            .book_type(BookType::L1_MBP)
            .starting_balances(vec![Money::from("1_000_000 USD")])
            .fee_model(FeeModelAny::MakerTaker(MakerTakerFeeModel::new(fee, fee)).into())
            // Half of the market orders slip one tick. The seed makes every run the same.
            .fill_model(FillModelHandle::new(DefaultFillModel::new(1.0, 0.5, Some(42))?))
            .latency_model(LatencyModelHandle::new(StaticLatencyModel::new(
                DurationNanos::from_millis(50),
                zero,
                zero,
                zero,
            )))
            .build()?,
    )?;
    engine.add_instrument(&instrument)?;
    engine.add_strategy(Trend {
        core: StrategyCore::new(StrategyConfig::default()),
        instrument: instrument.id(),
        size: Quantity::from("100000"),
        mids: VecDeque::new(),
    })?;
    engine.add_data(synthetic_quotes(&instrument)?, None, true, true)?;

    engine.kernel_mut().risk_engine.borrow_mut().set_trading_state(state);
    engine.run(None, None, None, false)?;
    Ok((engine.get_result().total_positions, engine.get_canonical_result()?))
}

fn main() -> anyhow::Result<()> {
    let (positions, first) = backtest(TradingState::Active)?;
    let (_, second) = backtest(TradingState::Active)?;
    assert!(positions > 0);
    assert_eq!(first.digest()?, second.digest()?);

    // The kill switch: the strategy still sends orders, risk denies them all.
    let (halted, _) = backtest(TradingState::Halted)?;
    assert_eq!(halted, 0);
    println!("{positions} positions, repeatable");
    Ok(())
}
```
