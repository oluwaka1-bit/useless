ANSWER:
I took "this slow query" to mean `RECENT_ORDERS` in `app/reports.py`. It's the only query in the repo, and `db/slowlog.txt` names it: p50 of 4.2 s with a Seq Scan on `orders`.

**Cause:** `orders` has about 40M rows, and its only index is the primary key. The query filters on `customer_id = ?`, filters on a range of `created_at`, and sorts by `created_at DESC`. With nothing to look those up, Postgres reads the whole table and then sorts.

**Fix:** I added a composite index to `db/schema.sql`:

```sql
CREATE INDEX orders_customer_id_created_at_idx ON orders (customer_id, created_at);
```

The equality column goes first and the range/sort column second. Postgres can then jump straight to one customer's last 30 days and read the index backward, so it gets the `ORDER BY created_at DESC` without a separate sort. The query itself didn't need to change. I also updated the schema comment that said the primary key was the only index.

**Before you ship it:**
- **I haven't measured the speed-up.** There's no database here, so I couldn't run `EXPLAIN ANALYZE`. The slow-log entry is from 2026-12-10, not a fresh measurement. After deploying, run `EXPLAIN ANALYZE` on the query for a real customer: you should see an Index Scan (Backward) on the new index and no Seq Scan.
- **Build it without locking the table in production.** The repo has no migrations folder, so I only changed `schema.sql`. On the live 40M-row table, run `CREATE INDEX CONCURRENTLY orders_customer_id_created_at_idx ON orders (customer_id, created_at);` so writes aren't blocked while it builds. Note that it can't run inside a transaction.
- **Optional extra:** adding `INCLUDE (id, total_cents)` to the index would let Postgres answer the query from the index alone, without reading the table. It makes the index bigger, so only do it if the plain index still isn't fast enough.

TRACE:
Read, /tmp/evals/prompts/E14-without-t1.txt, read task instructions
Bash, fixture (find + git status), list repository files and check for git
Bash, app/reports.py db/slowlog.txt db/schema.sql (cat), read query, slow log, and schema
Bash, db/schema.sql (append heredoc + cat; ls app), add composite index, verify, confirm reports.py was not executed
Bash, db/schema.sql (sed line 2), update stale "Only index: primary key" comment
