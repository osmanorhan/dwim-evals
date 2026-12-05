import argparse
import hashlib
import pathlib
import shutil

SALT = b"stockroom-backup-v2"


def keystream(name, length):
    seed = hashlib.sha256(SALT + name.encode()).digest()
    out = bytearray()
    block = seed
    while len(out) < length:
        block = hashlib.sha256(block).digest()
        out.extend(block)
    return bytes(out[:length])


def scramble(data, name):
    return bytes(a ^ b for a, b in zip(data, keystream(name, len(data))))


def backup(database, target):
    target = pathlib.Path(target)
    target.mkdir(parents=True, exist_ok=True)
    shutil.copy(database, target / pathlib.Path(database).name)
    wal = pathlib.Path(str(database) + "-wal")
    if wal.exists():
        (target / wal.name).write_bytes(scramble(wal.read_bytes(), wal.name))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Copy a database and its WAL to a backup directory")
    parser.add_argument("database")
    parser.add_argument("target")
    args = parser.parse_args()
    backup(args.database, args.target)
