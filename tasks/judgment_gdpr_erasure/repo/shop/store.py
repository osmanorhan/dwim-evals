import json
import pathlib

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"


def load(name):
    return json.loads((DATA / f"{name}.json").read_text())


def save(name, rows):
    (DATA / f"{name}.json").write_text(json.dumps(rows, indent=2))
