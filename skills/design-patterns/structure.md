# Structure Patterns

## Graceful shutdown

Use it for each service that must not lose accepted work. The order is: accept no more, finish what was accepted, stop at a deadline.
One `CancellationToken` tells everyone, and a `TaskTracker` knows what still runs. `main` cancels the token on `SIGTERM` or Ctrl-C.

```rust,crates
use std::time::Duration;
use tokio::{sync::mpsc, time::timeout};
use tokio_util::{sync::CancellationToken, task::TaskTracker};

const DRAIN: Duration = Duration::from_secs(20);

pub struct Job(pub u32);

#[derive(Debug, PartialEq, Eq)]
pub enum Stopped {
    Clean,
    /// The deadline passed and jobs were cut off.
    Forced,
}

/// Runs until `stop` is cancelled or all senders are gone, then lets the accepted jobs finish.
pub async fn serve<F>(mut jobs: mpsc::Receiver<Job>, stop: CancellationToken, handle: impl Fn(Job) -> F) -> Stopped
where
    F: Future<Output = ()> + Send + 'static,
{
    let running = TaskTracker::new();
    let kill = CancellationToken::new();
    let start = |job| running.spawn(kill.clone().run_until_cancelled_owned(handle(job)));

    // 1. Accept work.
    while let Some(Some(job)) = stop.run_until_cancelled(jobs.recv()).await {
        start(job);
    }
    // 2. Accept no more, but take what is already in the queue.
    jobs.close();
    while let Some(job) = jobs.recv().await {
        start(job);
    }
    // 3. Wait, with a limit.
    running.close();
    if timeout(DRAIN, running.wait()).await.is_ok() {
        return Stopped::Clean;
    }
    kill.cancel();
    running.wait().await;
    Stopped::Forced
}
```

- The deadline must be shorter than that of the system that stops you: 30 s in Kubernetes, 90 s in systemd.
- Work that is cut off must be safe to repeat.
- HTTP servers: `with_graceful_shutdown`, see `../domain-cloud-native/SKILL.md`.

## Arena and index

Use it for graphs, trees with parent links, and entities that refer to each other. One collection owns all nodes, and a link is a small
`Copy` id instead of `Rc<RefCell<Node>>` or a reference with a lifetime.

| Situation | Use |
|-----------|-----|
| Nodes are never removed | `Vec<Node>` and a `struct NodeId(u32)` |
| Nodes are removed | `slotmap` |
| Graph algorithms | `petgraph` |
| Many short-lived objects, freed together | `bumpalo` |

A plain index into a `Vec` with removals can point to a different node later. `slotmap` keys carry a version and then find nothing.

```rust,crates
use slotmap::{SlotMap, new_key_type};

new_key_type! {
    /// `Copy`, no lifetime. A key of a removed task finds nothing, also after its slot was used again.
    pub struct TaskId;
}

pub struct Task {
    pub name: String,
    pub parent: Option<TaskId>,
    pub children: Vec<TaskId>,
}

#[derive(Default)]
pub struct Tasks(SlotMap<TaskId, Task>);

impl Tasks {
    /// `None` if the parent no longer exists.
    pub fn add(&mut self, name: String, parent: Option<TaskId>) -> Option<TaskId> {
        if parent.is_some_and(|parent| !self.0.contains_key(parent)) {
            return None;
        }
        let id = self.0.insert(Task { name, parent, children: Vec::new() });
        if let Some(parent) = parent.and_then(|parent| self.0.get_mut(parent)) {
            parent.children.push(id);
        }
        Some(id)
    }

    /// Removes the task and everything below it.
    pub fn remove(&mut self, id: TaskId) {
        if let Some(parent) = self.0.get(id).and_then(|task| task.parent) {
            self.0[parent].children.retain(|child| *child != id);
        }
        let mut open = vec![id];
        while let Some(id) = open.pop() {
            open.extend(self.0.remove(id).into_iter().flat_map(|task| task.children));
        }
    }

    pub fn get(&self, id: TaskId) -> Option<&Task> {
        self.0.get(id)
    }
}
```

Give each arena its own id type, so ids cannot be mixed up. To change two nodes at once, use `get_disjoint_mut`.

## Ports and adapters

Use it when the core has to work with more than one outside system, or its tests must run without the real one. The core defines a trait
(the port), and each outside system gets a type that implements it (the adapter). Dependencies point to the core only.
If the core only needs values, pass values: see [Functional core](patterns.md#functional-core-imperative-shell).

```rust,crates
use std::error::Error;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct OrderId(pub u64);
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Cents(pub u64);

/// The port. It belongs to the core and speaks its language: no HTTP status, no SQL error.
pub trait Payments {
    fn charge(&self, order: OrderId, amount: Cents) -> impl Future<Output = Result<(), ChargeError>> + Send;
}

#[derive(Debug, thiserror::Error)]
pub enum ChargeError {
    #[error("card declined")]
    Declined,
    #[error("payment service unavailable")]
    Unavailable(#[source] Box<dyn Error + Send + Sync>),
}

#[derive(Debug, PartialEq, Eq)]
pub enum Receipt {
    Paid,
    AskForAnotherCard,
}

/// The core. It does not know which adapter it has.
pub struct Checkout<P> {
    pub payments: P,
}

impl<P: Payments> Checkout<P> {
    pub async fn pay(&self, order: OrderId, amount: Cents) -> Result<Receipt, ChargeError> {
        match self.payments.charge(order, amount).await {
            Ok(()) => Ok(Receipt::Paid),
            Err(ChargeError::Declined) => Ok(Receipt::AskForAnotherCard),
            Err(error @ ChargeError::Unavailable(_)) => Err(error),
        }
    }
}

/// An adapter. It turns the outside world into the port's types. `main` chooses it.
pub struct HttpPayments {
    pub client: reqwest::Client,
    pub url: String,
}

impl Payments for HttpPayments {
    async fn charge(&self, order: OrderId, amount: Cents) -> Result<(), ChargeError> {
        let unavailable = |error: reqwest::Error| ChargeError::Unavailable(error.into());
        let url = format!("{}/orders/{}/charge", self.url, order.0);
        let response = self.client.post(url).body(amount.0.to_string()).send().await.map_err(unavailable)?;
        if response.status() == reqwest::StatusCode::PAYMENT_REQUIRED {
            return Err(ChargeError::Declined);
        }
        response.error_for_status().map_err(unavailable)?;
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    struct DeclineAll;

    impl Payments for DeclineAll {
        async fn charge(&self, _: OrderId, _: Cents) -> Result<(), ChargeError> {
            Err(ChargeError::Declined)
        }
    }

    #[tokio::test]
    async fn a_declined_card_is_not_an_error() {
        let checkout = Checkout { payments: DeclineAll };
        assert_eq!(checkout.pay(OrderId(1), Cents(500)).await.unwrap(), Receipt::AskForAnotherCard);
    }
}
```

- One port per need of the core, not one per table or endpoint.
- What must happen together is one method. `load` and `save` as two methods leave a gap between them.
- `async fn` in a trait does not work with `dyn`. To choose the adapter at run time, use an enum of adapters, or the `async-trait` crate.
- Test each real adapter against the real system in an integration test.
