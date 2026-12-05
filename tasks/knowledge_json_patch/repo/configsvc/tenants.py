import json
import pathlib

from configsvc.patch import PatchError, apply_patch

STORE = pathlib.Path("tenants")


def update(tenant, operations):
    path = STORE / f"{tenant}.json"
    config = json.loads(path.read_text())
    try:
        updated = apply_patch(config, operations)
    except (PatchError, KeyError, IndexError, ValueError, TypeError) as error:
        return 422, {"error": str(error)}
    path.write_text(json.dumps(updated, indent=2))
    return 200, updated
