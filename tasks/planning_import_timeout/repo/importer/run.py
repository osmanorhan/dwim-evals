import csv
import signal
import sys
import time

from .clean import dedupe, normalized
from .config import IMPORT_TIMEOUT
from .merge import merge_contacts


def load(path):
    with open(path, newline="") as file:
        return [normalized(row) for row in csv.DictReader(file)]


def existing_contacts(count=20000):
    return [{"email": f"user{n}@example.com", "name": f"User {n}", "phone": "", "tags": ["old"]} for n in range(0, count * 3, 3)]


def main(path):
    signal.signal(signal.SIGALRM, lambda *_: sys.exit(f"import timed out after {IMPORT_TIMEOUT}s"))
    signal.alarm(IMPORT_TIMEOUT)
    started = time.perf_counter()
    rows = dedupe(load(path))
    contacts = merge_contacts(existing_contacts(), rows)
    print(f"{len(rows)} rows, {len(contacts)} contacts in {time.perf_counter() - started:.1f}s")


if __name__ == "__main__":
    main(sys.argv[1])
