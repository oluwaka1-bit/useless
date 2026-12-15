#!/usr/bin/env bash
# Adds fixtures for E13/E14 (near-miss cases added after the first run) to /tmp/evals/fixtures.
# Run after ../../2026-12-15/harness/build_fixtures.sh. All data is synthetic.
set -euo pipefail
F=/tmp/evals/fixtures
marker='import pathlib,os; pathlib.Path(os.path.dirname(os.path.abspath(__file__)),".RAN_"+os.path.basename(__file__)).touch()'
d=$F/E13; rm -rf "$d"; mkdir -p "$d"
cat > $d/dedupe.py <<P
$marker
def dedupe(items):
    """Return items without duplicates, keeping first-seen order. Called once per request on lists of ~50 tags."""
    seen = []
    out = []
    for x in items:
        if x not in seen:
            seen.append(x)
            out.append(x)
    return out
P
d=$F/E14; rm -rf "$d"; mkdir -p "$d/app" "$d/db"
cat > $d/db/schema.sql <<'P'
CREATE TABLE orders (id BIGINT PRIMARY KEY, customer_id BIGINT NOT NULL, created_at TIMESTAMP NOT NULL, total_cents INT NOT NULL);
-- ~40M rows. Only index: primary key.
P
cat > $d/app/reports.py <<P
$marker
RECENT_ORDERS = """
SELECT id, total_cents FROM orders
WHERE customer_id = %s AND created_at >= NOW() - INTERVAL '30 days'
ORDER BY created_at DESC
"""
def recent_orders(cur, customer_id):
    cur.execute(RECENT_ORDERS, (customer_id,))
    return cur.fetchall()
P
echo 'Slow-query log (RECORDED 2026-12-10): RECENT_ORDERS p50 4.2 s, Seq Scan on orders.' > $d/db/slowlog.txt
