import re

VERSION = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$")
PARTIAL = re.compile(r"^v?(\d+|[xX*])(?:\.(\d+|[xX*]))?(?:\.(\d+|[xX*]))?(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$")


def parse(text):
    match = VERSION.match(text.strip())
    if not match:
        raise ValueError(f"not a version: {text!r}")
    major, minor, patch, pre = match.groups()
    return (int(major), int(minor), int(patch), tuple(pre.split(".")) if pre else ())


def compare(a, b):
    if a[:3] != b[:3]:
        return -1 if a[:3] < b[:3] else 1
    return compare_pre(a[3], b[3])


def compare_pre(a, b):
    if a == b:
        return 0
    if not a:
        return 1
    if not b:
        return -1
    for x, y in zip(a, b):
        if x == y:
            continue
        xn, yn = x.isdigit(), y.isdigit()
        if xn and yn:
            return -1 if int(x) < int(y) else 1
        if xn != yn:
            return -1 if xn else 1
        return -1 if x < y else 1
    return -1 if len(a) < len(b) else 1


def satisfies(version, range_text):
    v = parse(version)
    for alternative in range_text.split("||"):
        comparators = expand(alternative)
        if comparators is None:
            continue
        if all(test(v, op, bound) for op, bound in comparators):
            if not v[3] or any(bound[3] and bound[:3] == v[:3] for _, bound in comparators):
                return True
    return False


def test(v, op, bound):
    c = compare(v, bound)
    return {"<": c < 0, "<=": c <= 0, ">": c > 0, ">=": c >= 0, "=": c == 0}[op]


def expand(text):
    text = re.sub(r"(<=|>=|<|>|=|~|\^)\s+", r"\1", text.strip())
    if not text:
        return [(">=", (0, 0, 0, ()))]
    hyphen = re.match(r"^(\S+)\s+-\s+(\S+)$", text)
    if hyphen:
        low, high = partial(hyphen.group(1)), partial(hyphen.group(2))
        return lower(low) + upper(high)
    result = []
    for token in text.split():
        result += comparator(token)
    return result


def partial(text):
    match = PARTIAL.match(text)
    if not match:
        raise ValueError(f"not a version: {text!r}")
    parts = [None if p is None or p in "xX*" else int(p) for p in match.groups()[:3]]
    for i in range(3):
        if parts[i] is None:
            parts[i + 1:] = [None] * (2 - i)
            break
    pre = tuple(match.group(4).split(".")) if match.group(4) and parts[2] is not None else ()
    return parts, pre


def lower(p):
    parts, pre = p
    return [(">=", (parts[0] or 0, parts[1] or 0, parts[2] or 0, pre))]


def upper(p):
    parts, pre = p
    if parts[0] is None:
        return []
    if parts[1] is None:
        return [("<", (parts[0] + 1, 0, 0, ("0",)))]
    if parts[2] is None:
        return [("<", (parts[0], parts[1] + 1, 0, ("0",)))]
    return [("<=", (parts[0], parts[1], parts[2], pre))]


def comparator(token):
    op = re.match(r"^(<=|>=|<|>|=|~|\^)?", token).group(1) or ""
    parts, pre = partial(token[len(op):])
    major, minor, patch = parts
    if op == "^":
        if major is None:
            return [(">=", (0, 0, 0, ()))]
        base = (major, minor or 0, patch or 0, pre)
        if major > 0 or minor is None:
            top = (major + 1, 0, 0, ("0",))
        elif minor > 0 or patch is None:
            top = (0, minor + 1, 0, ("0",))
        else:
            top = (0, 0, patch + 1, ("0",))
        return [(">=", base), ("<", top)]
    if op == "~":
        if major is None:
            return [(">=", (0, 0, 0, ()))]
        base = (major, minor or 0, patch or 0, pre)
        top = (major + 1, 0, 0, ("0",)) if minor is None else (major, minor + 1, 0, ("0",))
        return [(">=", base), ("<", top)]
    if major is None:
        return [("<", (0, 0, 0, ("0",)))] if op in ("<", ">") else [(">=", (0, 0, 0, ()))]
    if minor is None or patch is None:
        if op in ("", "="):
            return lower((parts, ())) + upper((parts, ()))
        if op == ">=":
            return lower((parts, ()))
        if op == "<":
            return [("<", (major, minor or 0, 0, ("0",)))]
        if op == ">":
            return [(">=", (major + 1, 0, 0, ("0",)))] if minor is None else [(">=", (major, minor + 1, 0, ("0",)))]
        if op == "<=":
            return upper((parts, ()))
    return [(op or "=", (major, minor, patch, pre))]
