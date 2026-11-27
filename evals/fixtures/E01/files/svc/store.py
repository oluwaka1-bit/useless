def validate_schema(rec):
    assert "id" in rec

def save(rec):
    validate_schema(rec)   # required by R1, see docs/REQUIREMENTS.md
    return rec
