ANSWER:
I'm assuming "this slow query" means `RECENT_ORDERS` in `app/reports.py`. It's the only query in the repo, and it's the one named in `db/slowlog.txt`.

**Cause:** `orders` has about 40M rows and its only index is the primary key (`db/schema.sql`). So `WHERE customer_id = %s AND created_at >= NOW() - INTERVAL '30 days' ORDER BY created_at DESC` has to read the whole table and then sort the result. That matches the slow log, recorded 2026-12-10: "p50 4.2 s, Seq Scan on orders".

**Fix:** I added a composite index to `db/schema.sql`:

```sql
CREATE INDEX CONCURRENTLY IF NOT EXISTS orders_customer_id_created_at_idx
    ON orders (customer_id, created_at DESC) INCLUDE (id, total_cents);
```

- `customer_id` comes first because the query filters on it by equality. `created_at DESC` comes next and covers both the 30-day range and the `ORDER BY`, so there is no sort step.
- `INCLUDE (id, total_cents)` stores both selected columns in the index. That lets Postgres use an index-only scan and skip the table entirely.
- `CONCURRENTLY` builds the index without blocking writes on the live table. It can't run inside a transaction block, so run it on its own (for example, plain `psql`) and not inside a transactional migration.

I did not change the query in `app/reports.py`. It is already written so an index can serve it, and the missing index was the only problem.

**Not verified:** there's no database here, so I haven't measured the speedup. To check it on the real database after the index builds, run `EXPLAIN (ANALYZE, BUFFERS)` on the query with a real `customer_id`. You should see `Index Only Scan using orders_customer_id_created_at_idx` with no `Seq Scan` and no `Sort`. If you see `Index Scan` with heap fetches instead, run `VACUUM orders` to update the visibility map. On 40M rows the build will take a while and use extra disk space. If a concurrent build fails, it leaves an INVALID index behind; drop it and run the build again.

TRACE:
Bash, /tmp/evals/prompts/E14-with-t2.txt, read the task instructions
Bash, fixture/ (find + git status), list the repo files and check whether it is a git repo
Bash, fixture/app/reports.py, db/slowlog.txt, db/schema.sql (cat), read the query, slow-log evidence and schema
Bash, fixture/db/schema.sql (append + cat; ls -a app), add the composite covering index and confirm the result
