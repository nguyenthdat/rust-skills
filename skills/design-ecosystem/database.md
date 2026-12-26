# Database

**Default: `sqlx` with SQL you write yourself.** Use `sea-query` only when the shape of a query depends on input, such as a
search with optional filters. No ORM.

| Need | Use |
|------|-----|
| Fixed query | `sqlx::query!`, `query_as!`, `query_scalar!`: checked against a real schema at compile time |
| Optional filters, sorting, columns | `sea-query` 1 + `sea-query-sqlx` 0.9 (for `sqlx` 0.9; it replaces `sea-query-binder`) |
| Schema changes | `sqlx::migrate!()` |

## Rules

- **Never put input into SQL with `format!`.** Bind it. Since 0.9 `sqlx` accepts only `&'static str`; `AssertSqlSafe` is for SQL
  that a builder made. A column name for sorting comes from an enum.
- **Compile-time checks** need `DATABASE_URL` at build time. For CI, run `cargo sqlx prepare`, commit `.sqlx`, build without
  `DATABASE_URL`, and run `cargo sqlx prepare --check` against a database. The macros do not check whether a bound value may be
  null.
- **Pool:** one per process, cloned. Defaults are 10 connections and a 30 s wait. Instances × `max_connections` must stay
  under the server's limit. Use a short `acquire_timeout`, so overload fails fast.
- **Transactions:** pass `&mut *tx`. A dropped transaction rolls back, so `?` is safe. Keep network calls out of it.
- **Read, then write:** put the condition into the `UPDATE`, as in `pay` below, or lock with `SELECT ... FOR UPDATE`.
- **N+1:** no query inside a loop. Join, or load all children with `WHERE order_id = ANY($1)` and a `&[i64]`.
- **Migrations:** never edit one that has run. Add `println!("cargo:rerun-if-changed=migrations")` to `build.rs`.
- **Types:** map a database enum with `sqlx::Type` and an id with a `#[sqlx(transparent)]` newtype.
- **Tests:** `#[sqlx::test]` creates a database per test and runs the migrations. Test on the database you ship.

## Example

```sql
-- migrations/0001_orders.sql
CREATE TYPE order_status AS ENUM ('open', 'paid', 'cancelled');
CREATE TABLE orders (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer BIGINT NOT NULL,
    status order_status NOT NULL DEFAULT 'open',
    total_cents BIGINT NOT NULL
);
CREATE TABLE payments (order_id BIGINT NOT NULL REFERENCES orders (id), cents BIGINT NOT NULL);
```

```rust,crates
// sqlx features: runtime-tokio, tls-rustls, postgres. sea-query-sqlx feature: sqlx-postgres.
use sea_query::{Expr, ExprTrait, Iden, PostgresQueryBuilder, Query};
use sea_query_sqlx::SqlxBinder;
use sqlx::{AssertSqlSafe, PgPool, postgres::PgPoolOptions};
use std::time::Duration;

#[derive(Clone, Copy, Debug, PartialEq, Eq, sqlx::Type)]
#[sqlx(type_name = "order_status", rename_all = "lowercase")]
pub enum Status { Open, Paid, Cancelled }

#[derive(Debug, sqlx::FromRow)]
pub struct Order { pub id: i64, pub customer: i64, pub status: Status, pub total_cents: i64 }

pub async fn connect(url: &str) -> Result<PgPool, sqlx::Error> {
    let pool = PgPoolOptions::new()
        .max_connections(10)
        .acquire_timeout(Duration::from_secs(3))
        .connect(url)
        .await?;
    sqlx::migrate!().run(&pool).await?;
    Ok(pool)
}

/// Fixed SQL: checked against the real schema at compile time.
pub async fn order(pool: &PgPool, id: i64) -> sqlx::Result<Option<Order>> {
    sqlx::query_as!(
        Order,
        r#"SELECT id, customer, status AS "status: Status", total_cents FROM orders WHERE id = $1"#,
        id
    )
    .fetch_optional(pool)
    .await
}

/// Both changes or neither. Returns false when the order is not open.
pub async fn pay(pool: &PgPool, id: i64) -> sqlx::Result<bool> {
    let mut tx = pool.begin().await?;
    let paid = sqlx::query_scalar!(
        "UPDATE orders SET status = 'paid' WHERE id = $1 AND status = 'open' RETURNING total_cents",
        id
    )
    .fetch_optional(&mut *tx)
    .await?;
    let Some(cents) = paid else { return Ok(false) };
    sqlx::query!("INSERT INTO payments (order_id, cents) VALUES ($1, $2)", id, cents)
        .execute(&mut *tx)
        .await?;
    tx.commit().await?;
    Ok(true)
}

#[derive(Iden)]
enum Orders { Table, Id, Customer, Status, TotalCents }

#[derive(Default)]
pub struct Filter { pub customers: Vec<i64>, pub min_cents: Option<i64> }

/// The shape of this query depends on the request, so `sea-query` builds it.
pub async fn search(pool: &PgPool, filter: Filter) -> sqlx::Result<Vec<Order>> {
    let mut query = Query::select();
    query
        .columns([Orders::Id, Orders::Customer, Orders::Status, Orders::TotalCents])
        .from(Orders::Table)
        .order_by(Orders::Id, sea_query::Order::Asc)
        .limit(100);
    if !filter.customers.is_empty() {
        query.and_where(Expr::col(Orders::Customer).is_in(filter.customers));
    }
    if let Some(min) = filter.min_cents {
        query.and_where(Expr::col(Orders::TotalCents).gte(min));
    }
    let (sql, values) = query.build_sqlx(PostgresQueryBuilder);
    sqlx::query_as_with(AssertSqlSafe(sql), values).fetch_all(pool).await
}

#[cfg(test)]
mod tests {
    use super::*;

    #[sqlx::test]
    async fn pays_once(pool: PgPool) -> sqlx::Result<()> {
        let id = sqlx::query_scalar!("INSERT INTO orders (customer, total_cents) VALUES (7, 500) RETURNING id")
            .fetch_one(&pool)
            .await?;
        assert!(pay(&pool, id).await?);
        assert!(!pay(&pool, id).await?);
        assert_eq!(order(&pool, id).await?.map(|o| o.status), Some(Status::Paid));

        let found = search(&pool, Filter { customers: vec![7, 8], min_cents: Some(500) }).await?;
        assert_eq!(found.len(), 1);
        assert!(search(&pool, Filter { min_cents: Some(501), ..Default::default() }).await?.is_empty());
        Ok(())
    }
}
```
