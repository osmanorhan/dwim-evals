def columns(records):
    seen = set()
    for record in records:
        seen |= set(record)
    order = [name for name in ("id",) if name in seen]
    return order + [name for name in seen if name not in order]
