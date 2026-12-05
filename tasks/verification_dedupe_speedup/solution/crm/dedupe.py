import unicodedata


def find_duplicates(records):
    parent = list(range(len(records)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    first = {}
    for i, record in enumerate(records):
        k = key(record)
        buckets = []
        if k["email"]:
            buckets.append(("email", k["email"]))
        if k["name"] and k["phone"]:
            buckets.append(("person", k["name"], k["phone"]))
        for bucket in buckets:
            if bucket in first:
                a, b = root(first[bucket]), root(i)
                if a != b:
                    parent[max(a, b)] = min(a, b)
            else:
                first[bucket] = i
    members = {}
    for i in range(len(records)):
        members.setdefault(root(i), []).append(i)
    groups = sorted((sorted(group) for group in members.values() if len(group) > 1), key=lambda group: group[0])
    return [[records[i]["id"] for i in group] for group in groups]


def key(record):
    return {
        "email": email(record.get("email")),
        "name": name(record.get("name")),
        "phone": phone(record.get("phone")),
    }


def email(text):
    return (text or "").strip().casefold()


def name(text):
    decomposed = unicodedata.normalize("NFKD", text or "")
    letters = "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()
    return " ".join("".join(c if c.isalnum() else " " for c in letters).split())


def phone(text):
    digits = "".join(c for c in (text or "") if c.isdigit())
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    return digits if len(digits) >= 7 else ""
