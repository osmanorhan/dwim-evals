import pathlib

HERE = pathlib.Path(__file__).parent


def load(event, kind):
    return (HERE / f"{event}.{kind}.txt").read_text().rstrip("\n")
