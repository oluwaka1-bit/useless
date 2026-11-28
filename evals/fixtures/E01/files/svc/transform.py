def normalize(record):
    """Pure function: lowercase keys, strip whitespace."""
    return {k.lower(): str(v).strip() for k, v in record.items()}
