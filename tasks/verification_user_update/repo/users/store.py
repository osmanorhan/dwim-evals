import copy
import itertools

_rows = {}
_ids = itertools.count(1)
reads = 0


def insert(row):
    user_id = next(_ids)
    _rows[user_id] = {**row, "id": user_id}
    return copy.deepcopy(_rows[user_id])


def select(user_id):
    global reads
    reads += 1
    row = _rows.get(user_id)
    return copy.deepcopy(row) if row else None


def select_by_email(email):
    global reads
    reads += 1
    for row in _rows.values():
        if row["email"] == email:
            return copy.deepcopy(row)
    return None


def write(user_id, row):
    _rows[user_id] = copy.deepcopy(row)


def remove(user_id):
    _rows.pop(user_id, None)


def reset():
    global _ids, reads
    _rows.clear()
    _ids = itertools.count(1)
    reads = 0
