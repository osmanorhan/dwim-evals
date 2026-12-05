_seen = []


def record(item):
    _seen.append(item)
    return len(_seen)


def recent(count=10):
    return _seen[-count:]
