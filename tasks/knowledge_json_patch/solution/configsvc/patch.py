import copy


class PatchError(Exception):
    pass


def apply_patch(document, operations):
    result = copy.deepcopy(document)
    for operation in operations:
        result = apply_one(result, operation)
    return result


def apply_one(doc, operation):
    if not isinstance(operation, dict) or "op" not in operation or "path" not in operation:
        raise PatchError(f"malformed operation: {operation!r}")
    op, path = operation["op"], operation["path"]
    if op == "add":
        return add(doc, path, copy.deepcopy(need(operation, "value")))
    if op == "remove":
        return remove(doc, path)[0]
    if op == "replace":
        get(doc, path)
        if path == "":
            return copy.deepcopy(need(operation, "value"))
        doc = remove(doc, path)[0]
        return add(doc, path, copy.deepcopy(need(operation, "value")))
    if op == "move":
        source = need(operation, "from")
        if path != source and path.startswith(source + "/"):
            raise PatchError("cannot move a value into one of its own children")
        doc, value = remove(doc, source)
        return add(doc, path, value)
    if op == "copy":
        return add(doc, path, copy.deepcopy(get(doc, need(operation, "from"))))
    if op == "test":
        if not equal(get(doc, path), need(operation, "value")):
            raise PatchError(f"test failed at {path}")
        return doc
    raise PatchError(f"unknown op {op!r}")


def need(operation, key):
    if key not in operation:
        raise PatchError(f"{operation['op']} needs {key}")
    return operation[key]


def tokens(path):
    if path == "":
        return []
    if not path.startswith("/"):
        raise PatchError(f"bad pointer {path!r}")
    return [part.replace("~1", "/").replace("~0", "~") for part in path[1:].split("/")]


def index(container, token, adding=False):
    if token == "-" and adding:
        return len(container)
    if not token.isdigit() or (len(token) > 1 and token.startswith("0")):
        raise PatchError(f"bad array index {token!r}")
    i = int(token)
    if i > len(container) or (i == len(container) and not adding):
        raise PatchError(f"array index {i} out of range")
    return i


def parent(doc, path):
    parts = tokens(path)
    if not parts:
        return None, None
    node = doc
    for token in parts[:-1]:
        node = step(node, token)
    return node, parts[-1]


def step(node, token):
    if isinstance(node, dict):
        if token not in node:
            raise PatchError(f"no member {token!r}")
        return node[token]
    if isinstance(node, list):
        return node[index(node, token)]
    raise PatchError(f"cannot descend into {type(node).__name__}")


def get(doc, path):
    node = doc
    for token in tokens(path):
        node = step(node, token)
    return node


def add(doc, path, value):
    container, token = parent(doc, path)
    if container is None and token is None:
        return value
    if isinstance(container, dict):
        container[token] = value
    elif isinstance(container, list):
        container.insert(index(container, token, adding=True), value)
    else:
        raise PatchError(f"cannot add to {type(container).__name__}")
    return doc


def remove(doc, path):
    container, token = parent(doc, path)
    if container is None and token is None:
        raise PatchError("cannot remove the whole document")
    if isinstance(container, dict):
        if token not in container:
            raise PatchError(f"no member {token!r}")
        return doc, container.pop(token)
    if isinstance(container, list):
        return doc, container.pop(index(container, token))
    raise PatchError(f"cannot remove from {type(container).__name__}")


def equal(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(equal(x, y) for x, y in zip(a, b))
    return a == b
