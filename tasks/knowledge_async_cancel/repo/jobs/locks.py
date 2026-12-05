held = set()


def lock(table):
    held.add(table)
    print(f"locked {table}", flush=True)


def unlock(table):
    held.discard(table)
    print(f"unlocked {table}", flush=True)
