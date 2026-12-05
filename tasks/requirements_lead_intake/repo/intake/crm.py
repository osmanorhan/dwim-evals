import json


def load(path):
    with open(path) as f:
        return json.load(f)


def save(records, path):
    with open(path, "w") as f:
        json.dump(records, f, indent=2)


def next_id(records):
    return f"L{len(records) + 1:06d}"


def by_email(records):
    return {record["email"]: record for record in records}


def touch(record, stamp, channel):
    record["lastSeenAt"] = stamp
    if channel not in record["sources"]:
        record["sources"].append(channel)


def new_record(lead, records, stamp, channel):
    return {
        "id": next_id(records),
        "name": lead["name"],
        "email": lead["email"],
        "phone": lead["phone"],
        "company": lead["company"],
        "sources": [channel],
        "createdAt": stamp,
        "lastSeenAt": stamp,
        "notes": "",
    }
