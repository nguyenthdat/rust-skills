---
name: domain-data
description: "Use when building a data pipeline, data lake or data warehouse in Rust: query engine, table format, loads, streaming. Keywords: data engineering, data warehouse, lakehouse, data lake, ETL, ELT, DataFusion, Polars, Arrow, Parquet, Iceberg, Delta Lake, delta-rs, Databend, Arroyo, object_store, partitioning, schema evolution, backfill, 数据仓库, 数据工程, 数据湖"
disable-model-invocation: true
---

# Data Engineering

> **Layer 3: Domain Constraints**

**Default: `datafusion` over Parquet files in object storage, with `deltalake` as table format.**

| Need | Use |
|------|-----|
| SQL, async service, own table sources or functions | `datafusion` |
| DataFrame work in a batch job or analysis | `polars` with `LazyFrame`. It blocks: use `spawn_blocking` in async code |
| Tables with upsert, delete and compaction from Rust | `deltalake` with the `datafusion` feature |
| Tables shared with other engines through a catalog | `iceberg`. Version 0.11 adds rows by append only, so let another engine merge and compact |
| S3, GCS, Azure or local files behind one API | `object_store` |
| Files without an engine | `parquet`, `arrow` |
| Warehouse server for many users | Databend, through `databend-driver` |
| Streaming SQL with windows, from Kafka to Iceberg | Arroyo, a server: install a release. The `arroyo` crate on crates.io stopped in 2023 |

**Versions must match.** The table crates bring their own DataFusion and Arrow: `deltalake` 1.1 needs DataFusion 55,
`iceberg-datafusion` 0.11 needs 54, the newest is 56. Pick the table crate first and take the DataFusion it uses.

## Rules

- **Idempotent loads:** the target depends on the input (day, source file), never on the run time. A replay replaces, it does
  not append. DataFusion cannot overwrite Parquet folders, so write one fixed file per load, or use a table format.
- **Keep the raw input** unchanged, so that you can rebuild every later table from it.
- **Partition** by a column most queries filter on, usually the day. Never by an id: that makes many tiny files.
- **File size:** aim for 100 to 500 MB (the defaults of Delta and Iceberg), and compact small files (`optimize` in `deltalake`).
- **Schema:** write it in code, do not infer it. Add only nullable columns: old files then read as null. A rename or a new type
  means a new column, or a table format that tracks it.
- **Stream** batches with `execute_stream` or a write. `collect` holds the whole result in memory.
- **Quality:** count rejected rows and stop the load above a limit. Check before you write, not after.
- **Money** is `Decimal128`, not a float. Times are UTC.
- **Scheduling:** we found no mature Rust counterpart to Airflow (checked 2026-12-26). Use the scheduler
  you have (cron, Kubernetes CronJob) with one idempotent command per day, or `apalis` for retries and schedules inside a Rust service.

## Example

`load.md`: read CSV, check it, write one Parquet file per day, replay it safely, query it.
