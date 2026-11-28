from svc.transform import normalize
from svc.store import save

def handle(record):
    first = normalize(record)
    audit(first)
    second = normalize(record)   # same input, same pure function
    save(second)

def audit(rec):
    print("audit", sorted(rec))
