---
name: sql-standards
description: "SQL and relational schema standards, PostgreSQL first: schema design, constraints, indexes, query correctness, transactions, safe migrations, security. Use when writing or reviewing .sql files, migrations, Prisma schemas, or raw queries."
---

# SQL standards

PostgreSQL-first; say so when a rule is engine-specific. The repository's conventions win over this file. Running a migration always needs the user's approval.

## Version baseline (checked 2026-12-15)

- Check the **server** version, not the client. PostgreSQL 19 is the latest major release; managed providers usually lag behind.
- 18+: `uuidv7()`, virtual generated columns (now the default kind), `NOT NULL … NOT VALID`, and `OLD`/`NEW` in `RETURNING`. 19 adds `REPACK (CONCURRENTLY)`.

## Schema

- Let the database enforce invariants: `NOT NULL` by default, `CHECK`, `UNIQUE`, and foreign keys with a deliberate `ON DELETE`. Application checks alone lose to concurrency.
- Keys: `bigint generated always as identity`, or UUIDv7 when IDs are created outside the database or exposed. Random UUIDv4 keys fragment large indexes.
- Types: `text` over `varchar(n)` unless the limit is a business rule; `timestamptz` for instants and `date` for calendar days; `numeric` or integer minor units for money, never `float`.
- Model with columns and tables first. `jsonb` is for data whose shape you do not control, not for avoiding a migration.
- A closed set is a `CHECK` or lookup table if it changes; a native enum only when it rarely does.
- `snake_case`, unquoted identifiers, one plural or singular convention, named constraints.

## Queries

- List columns; no `SELECT *` in application code.
- `NULL` is not equal to anything: use `IS NULL` and `IS DISTINCT FROM`. `NOT IN (subquery)` returns nothing if the subquery yields a `NULL`, so use `NOT EXISTS`.
- A `WHERE` condition on the right table turns a `LEFT JOIN` into an inner join; put it in `ON`.
- A join that multiplies rows breaks `SUM` and `COUNT`. Aggregate first, then join. `DISTINCT` added to hide duplicates is a symptom.
- Half-open ranges for time: `>= start AND < end`, never `BETWEEN` on timestamps.
- `ORDER BY` needs a unique tie-breaker when paginating. Prefer keyset pagination to a deep `OFFSET`.
- CTEs for readability. Batch instead of one query per row.

## Indexes and performance

- Index foreign keys and the columns real queries filter and sort by. PostgreSQL does not index foreign keys for you.
- Multi-column order: equality columns first, then range or sort. Use partial indexes for a hot subset and expression indexes for `lower(email)`.
- A function or cast on the column disables its plain index.
- Read `EXPLAIN (ANALYZE, BUFFERS)` on realistic data before and after. `ANALYZE` executes the statement, so wrap writes in a transaction you roll back.
- Every index slows writes; drop unused ones after checking usage statistics.

## Transactions and concurrency

- Keep transactions short, with no network calls inside.
- Read-modify-write needs protection: an atomic `UPDATE … SET n = n - 1 WHERE n > 0`, `SELECT … FOR UPDATE`, a version column, or `SERIALIZABLE` with retries.
- `INSERT … ON CONFLICT` instead of checking first and inserting after.
- Lock rows in a consistent order to avoid deadlocks. Queues use `FOR UPDATE SKIP LOCKED`.

## Safe migrations

- Expand, migrate, contract: add the new shape, backfill, switch the code, and remove the old one in a later release. Old and new code run together during a deploy.
- Set `lock_timeout` (for example `5s`) so a blocked `ALTER` does not queue all traffic behind it.
- `CREATE INDEX CONCURRENTLY` on live tables. It cannot run in a transaction, and a failure leaves an invalid index to drop.
- Add constraints as `NOT VALID`, then `VALIDATE CONSTRAINT` separately.
- Backfill in batches, outside the schema migration.
- Changing a column type can rewrite the table under an exclusive lock: check before running it.
- Never edit an applied migration. State the rollback, or say that there is none.
- Review the SQL an ORM generates: a rename often becomes drop plus add, which loses data.

## Security

- Bind parameters always. Identifiers cannot be bound, so pick them from an allow-list.
- The application role has least privilege: no superuser and no table ownership.
- With Supabase or any client that reaches the database directly, enable row-level security on every exposed table and test it as another user. `SECURITY DEFINER` functions set an explicit `search_path`.

## Testing

- Run migrations from an empty database and from a copy of the current schema.
- Test constraints and queries on the same engine and major version as production.

## Flag in review

- `UPDATE` or `DELETE` without `WHERE`; a destructive change with no backup or rollback.
- A new `NOT NULL` column with no default on a populated table.
- String-built SQL.
- A query inside a loop.
- A foreign key without an index or without a decided `ON DELETE`.
