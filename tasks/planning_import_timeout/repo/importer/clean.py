def normalized(row):
    return {
        "email": row["email"].strip().lower(),
        "name": " ".join(row["name"].split()),
        "phone": "".join(ch for ch in row["phone"] if ch.isdigit() or ch == "+"),
        "tags": sorted({tag.strip() for tag in row.get("tags", "").split(";") if tag.strip()}),
    }


def dedupe(rows):
    seen = []
    kept = []
    for row in rows:
        if row["email"] in seen:
            continue
        seen.append(row["email"])
        kept.append(row)
    return kept
