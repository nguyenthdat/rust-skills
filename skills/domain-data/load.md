# A Load That Can Be Replayed

CSV in, checked, one Parquet file per day out, then a query that skips the other days. Checked on 2026-12-26 with
DataFusion 56 (`parquet` and `sql` features).

```rust,crates
use chrono::NaiveDate;
use datafusion::{
    arrow::datatypes::{DataType, Field, Schema},
    dataframe::DataFrameWriteOptions,
    error::DataFusionError,
    prelude::*,
};
use futures::TryStreamExt;

const MAX_REJECTED: f64 = 0.05;
const DAY: NaiveDate = NaiveDate::from_ymd_opt(2026, 1, 31).unwrap(); // checked at compile time

#[derive(Debug, thiserror::Error)]
enum LoadError {
    #[error("{rejected} of {total} rows are invalid")]
    BadInput { rejected: usize, total: usize },
    #[error("the source is empty")]
    Empty,
    #[error(transparent)]
    Engine(#[from] DataFusionError),
}

/// Loads one day into `<lake>/day=<day>/orders.parquet`.
/// The path depends only on the day, so a replay replaces the file and adds no rows twice.
async fn load_day(
    ctx: &SessionContext,
    source: &str,
    lake: &str,
    day: NaiveDate,
) -> Result<usize, LoadError> {
    // Everything arrives as text: one bad number must not stop the whole file.
    let raw = Schema::new(
        ["order_id", "region", "amount"].map(|name| Field::new(name, DataType::Utf8, true)).to_vec(),
    );
    let typed = ctx.read_csv(source, CsvReadOptions::new().schema(&raw)).await?.select(vec![
        try_cast(col("order_id"), DataType::Int64).alias("order_id"),
        col("region"),
        try_cast(col("amount"), DataType::Decimal128(12, 2)).alias("amount"),
    ])?;
    let valid = typed
        .clone()
        .filter(col("order_id").is_not_null().and(col("amount").gt(lit(0))))?;

    let (total, rows) = (typed.count().await?, valid.clone().count().await?);
    let rejected = total - rows;
    if total == 0 {
        return Err(LoadError::Empty);
    }
    if rejected as f64 / total as f64 > MAX_REJECTED {
        return Err(LoadError::BadInput { rejected, total });
    }

    let target = format!("{lake}/day={day}/orders.parquet");
    let options = DataFrameWriteOptions::new().with_single_file_output(true);
    valid.write_parquet(&target, options, None).await?;
    Ok(rows)
}

#[tokio::main]
async fn main() -> Result<(), LoadError> {
    let ctx = SessionContext::new();
    for _ in 0..2 {
        println!("loaded {} rows", load_day(&ctx, "orders.csv", "lake/orders", DAY).await?);
    }

    // `day` comes from the path. A filter on it skips the files of other days.
    let lake = ParquetReadOptions::default()
        .table_partition_cols(vec![("day".into(), DataType::Date32)]);
    ctx.register_parquet("orders", "lake/orders", lake).await?;
    let query = "SELECT region, count(*) AS orders, sum(amount) AS revenue
                 FROM orders WHERE day = DATE '2026-01-31' GROUP BY region ORDER BY region";
    // Batches arrive one at a time. `collect` would hold the whole result in memory.
    let mut batches = ctx.sql(query).await?.execute_stream().await?;
    while let Some(batch) = batches.try_next().await? {
        println!("{batch:?}");
    }
    Ok(())
}
```

- `orders.csv` has the columns `order_id,region,amount`.
- For object storage, register the store with `ctx.register_object_store` and use `s3://` paths. The code stays the same.
- One file per day is safe for one writer. With several writers, or loads that change old rows, use `deltalake`.
- The input is read three times: two counts and the write. If it is large or remote, copy it next to the job first.
