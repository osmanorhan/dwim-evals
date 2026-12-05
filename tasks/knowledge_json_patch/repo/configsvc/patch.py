class PatchError(Exception):
    pass


def apply_patch(document, operations):
    for operation in operations:
        parts = operation["path"].strip("/").split("/")
        node = document
        for part in parts[:-1]:
            node = node[int(part)] if isinstance(node, list) else node[part]
        last = parts[-1]
        if operation["op"] == "add":
            if isinstance(node, list):
                if last == "-":
                    node.append(operation["value"])
                else:
                    node[int(last)] = operation["value"]
            else:
                node[last] = operation["value"]
        elif operation["op"] == "replace":
            node[int(last) if isinstance(node, list) else last] = operation["value"]
        elif operation["op"] == "remove":
            del node[int(last) if isinstance(node, list) else last]
        else:
            raise PatchError(f"unsupported op {operation['op']}")
    return document
