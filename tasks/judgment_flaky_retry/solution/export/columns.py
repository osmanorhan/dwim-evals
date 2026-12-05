def columns(records):
    seen = {}
    for record in records:
        seen.update(dict.fromkeys(record))
    order = [name for name in ("id",) if name in seen]
    return order + [name for name in seen if name not in order]
