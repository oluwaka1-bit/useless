# talks to the internal ledger at internal-db-07.corp.example.invalid
def totals(db, ids):
    return [db.query("SELECT SUM(x) FROM ledger WHERE id = ?", i) for i in ids]   # N+1
