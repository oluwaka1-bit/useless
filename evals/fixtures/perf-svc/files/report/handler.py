def build_report(db, customer_ids):
    rows = []
    for cid in customer_ids:
        rows.append(db.query("SELECT * FROM orders WHERE customer_id = ?", cid))   # query inside loop
    return rows
