import unicodedata


def find_duplicates(records):
    keys = [key(record) for record in records]
    groups = []
    placed = set()
    for i in range(len(records)):
        if i in placed:
            continue
        group = {i}
        frontier = [i]
        while frontier:
            current = frontier.pop()
            for j in range(len(records)):
                if j not in group and same(keys[current], keys[j]):
                    group.add(j)
                    frontier.append(j)
        placed |= group
        if len(group) > 1:
            groups.append([records[k]["id"] for k in sorted(group)])
    return groups


def same(a, b):
    if a["email"] and a["email"] == b["email"]:
        return True
    return bool(a["name"]) and bool(a["phone"]) and a["name"] == b["name"] and a["phone"] == b["phone"]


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
