def load_orders(db, ids):
    out = []
    for i in ids:
        out.append(db.query("SELECT * FROM orders WHERE id = ?", i))   # one query per id
    return out
