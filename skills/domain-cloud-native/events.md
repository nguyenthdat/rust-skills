# Event-Driven Design

For projects where services talk through events. If the caller needs an answer now, use a normal request instead.

**Default broker: Redpanda, with the `rdkafka` client.** Redpanda speaks the Kafka API and tests against librdkafka, the C
library inside `rdkafka`. Use the `cmake-build` feature if you have CMake.

**Apache Iggy** is a newer broker written in Rust, with its own protocol and the `iggy` client. Its docs say it is not at
1.0 yet and that clustering is "maturing toward production readiness". Clustering is off by default, its protocol and
settings can still change, and it needs three replicas to survive the loss of one. Use it where that is acceptable.

## Design

| Topic | Rule |
|-------|------|
| Event | A fact in the past tense: `order placed`, not `place order`. One service owns and publishes each type |
| Topic name | `<domain>.<entity>.v<major>`, such as `shop.orders.v1` |
| Fields | Unique event id, entity id, type, time, data. Trace context goes in the headers |
| Schema | Only add optional fields. A breaking change gets a new topic, and both run until consumers have moved |
| Format | JSON to start. Protobuf or Avro with a schema registry when several teams share topics |
| Key | The entity id. Order holds only inside one partition, and one key goes to one partition |
| Partitions | Choose enough at the start: adding some later moves keys and breaks their order |

`rdkafka` and Java clients place keys differently. If both write to a topic, set `partitioner=murmur2_random`.

## Delivery

- **Commit after processing.** A crash then repeats an event instead of losing it.
- **Idempotent consumer.** In one database transaction, insert the event id into a `processed` table and apply the change.
  If the id is already there, skip. `enable.idempotence` on the producer does not replace this.
- **Outbox.** Never write to the database and publish as two steps. Write the event to an `outbox` table in the same
  transaction, and let one relay task publish the rows in order and mark them. It may publish twice, so consumers still
  need the rule above.
- **Temporary failure** (database down): retry in place with backoff, below `max.poll.interval.ms` (5 minutes by default),
  or stop without a commit. Skipping ahead breaks the order.
- **Permanent failure** (cannot be parsed, breaks a rule): send it to a dead letter topic, then commit. Alert on that
  topic and have a way to replay it.
- Watch consumer lag.

## Example

```rust,crates
use rdkafka::{
    ClientConfig, Message,
    consumer::{CommitMode, Consumer, StreamConsumer},
    error::KafkaError,
    producer::{FutureProducer, FutureRecord},
};
use serde::{Deserialize, Serialize};
use std::{error::Error, time::Duration};
use uuid::Uuid;

const TOPIC: &str = "shop.orders.v1";
const DEAD_LETTERS: &str = "shop.orders.v1.billing.dlq";

#[derive(Debug, Serialize, Deserialize)]
struct Event {
    id: Uuid,
    order_id: Uuid,
    #[serde(flatten)]
    kind: OrderEvent,
}

#[derive(Debug, Serialize, Deserialize)]
#[serde(tag = "type", content = "data", rename_all = "snake_case")]
enum OrderEvent {
    Placed { total_cents: u64 },
    Cancelled,
}

#[derive(Debug, thiserror::Error)]
enum EventError {
    #[error("broker")]
    Kafka(#[from] KafkaError),
    #[error("event cannot be encoded")]
    Encode(#[from] serde_json::Error),
    #[error("handler failed, event not committed")]
    Handler(#[source] Box<dyn Error + Send + Sync>),
}

async fn send(producer: &FutureProducer, topic: &str, key: &[u8], body: &[u8]) -> Result<(), EventError> {
    let record = FutureRecord::to(topic).key(key).payload(body);
    producer.send(record, Duration::from_secs(5)).await.map_err(|(error, _)| error)?;
    Ok(())
}

async fn publish(producer: &FutureProducer, event: &Event) -> Result<(), EventError> {
    send(producer, TOPIC, event.order_id.to_string().as_bytes(), &serde_json::to_vec(event)?).await
}

/// `handle` must be idempotent and do its own retries.
async fn consume(
    consumer: &StreamConsumer,
    producer: &FutureProducer,
    mut handle: impl AsyncFnMut(Event) -> Result<(), Box<dyn Error + Send + Sync>>,
) -> Result<(), EventError> {
    loop {
        let message = match consumer.recv().await {
            Ok(message) => message,
            // The client reconnects by itself.
            Err(error) => {
                tracing::warn!(%error, "broker");
                continue;
            }
        };
        let body = message.payload().unwrap_or_default();
        match serde_json::from_slice(body) {
            Ok(event) => handle(event).await.map_err(EventError::Handler)?,
            Err(error) => {
                tracing::warn!(offset = message.offset(), %error, "dead letter");
                send(producer, DEAD_LETTERS, message.key().unwrap_or_default(), body).await?;
            }
        }
        consumer.commit_message(&message, CommitMode::Async)?;
    }
}

#[tokio::main]
async fn main() -> Result<(), EventError> {
    let brokers = std::env::var("KAFKA_BROKERS").unwrap_or("localhost:9092".into());
    let producer: FutureProducer = ClientConfig::new()
        .set("bootstrap.servers", &brokers)
        .set("enable.idempotence", "true")
        .create()?;
    let consumer: StreamConsumer = ClientConfig::new()
        .set("bootstrap.servers", &brokers)
        .set("group.id", "billing")
        .set("enable.auto.commit", "false")
        .set("auto.offset.reset", "earliest")
        .create()?;
    consumer.subscribe(&[TOPIC])?;

    let order_id = Uuid::now_v7();
    for kind in [OrderEvent::Placed { total_cents: 4200 }, OrderEvent::Cancelled] {
        publish(&producer, &Event { id: Uuid::now_v7(), order_id, kind }).await?;
    }
    consume(&consumer, &producer, async |event| {
        println!("{event:?}");
        Ok(())
    })
    .await
}
```
