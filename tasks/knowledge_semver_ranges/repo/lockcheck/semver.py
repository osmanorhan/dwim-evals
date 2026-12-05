import re


def parse(text):
    match = re.match(r"^v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$", text.strip())
    if not match:
        raise ValueError(f"not a version: {text!r}")
    major, minor, patch, pre = match.groups()
    return (int(major), int(minor), int(patch), pre or "")


def compare(a, b):
    if a[:3] != b[:3]:
        return -1 if a[:3] < b[:3] else 1
    if a[3] == b[3]:
        return 0
    if not a[3]:
        return 1
    if not b[3]:
        return -1
    return -1 if a[3] < b[3] else 1


def satisfies(version, range_text):
    v = parse(version)
    for alternative in range_text.split("||"):
        if all(matches(v, token) for token in alternative.split()):
            return True
    return False


def matches(v, token):
    if token in ("*", "x"):
        return True
    if token.startswith("^"):
        base = parse(token[1:])
        return compare(v, base) >= 0 and v[0] == base[0]
    if token.startswith("~"):
        base = parse(token[1:])
        return compare(v, base) >= 0 and v[:2] == base[:2]
    for op in (">=", "<=", ">", "<", "="):
        if token.startswith(op):
            c = compare(v, parse(token[len(op):]))
            return {">=": c >= 0, "<=": c <= 0, ">": c > 0, "<": c < 0, "=": c == 0}[op]
    return compare(v, parse(token)) == 0
