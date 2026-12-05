def merge_contacts(existing, uploaded):
    merged = list(existing)
    index = {contact["email"]: contact for contact in merged}
    for row in uploaded:
        match = index.get(row["email"])
        if match is None:
            merged.append(row)
            index[row["email"]] = row
        else:
            match["name"] = row["name"] or match["name"]
            match["phone"] = row["phone"] or match["phone"]
            match["tags"] = sorted(set(match["tags"]) | set(row["tags"]))
    return merged
