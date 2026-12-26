---
name: rust-database
description: "Rust database code: `sqlx` first, `sea-query` for queries built at run time."
# TTSR: rust-skills `design-ecosystem/database.md`.
# Condition: a database crate added to Cargo.toml.
condition:
  - '(?m)^[ \t]*(?:sqlx|diesel|diesel-async|sea-orm|sea-query|rusqlite|tokio-postgres|postgres|mysql|mysql_async)[ \t]*='
scope:
  - tool:edit(Cargo.toml)
  - tool:write(Cargo.toml)
trigger: manual # Antigravity only; omp uses `condition`
---

# Rust databases

Use `sqlx`. When a query must be built at run time, add `sea-query`. No ORM. Read `skill://design-ecosystem/database.md` if you have not yet.

If you have read it, or the project already made this choice, move on.
