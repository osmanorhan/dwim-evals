def merge_contacts(existing, uploaded):
    merged = list(existing)
    for row in uploaded:
        match = next((contact for contact in merged if contact["email"] == row["email"]), None)
        if match is None:
            merged.append(row)
        else:
            match["name"] = row["name"] or match["name"]
            match["phone"] = row["phone"] or match["phone"]
            match["tags"] = sorted(set(match["tags"]) | set(row["tags"]))
    return merged
