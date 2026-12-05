import csv
import json
import os
import re

REASONS = ["missing_name", "missing_email", "invalid_email", "no_consent"]


def submit(batch_path, crm_path="data/crm_leads.json", sources="data/sources.csv", out="out", now=None):
    with open(batch_path) as f:
        batch = json.load(f)
    with open(crm_path) as f:
        original = f.read()
    records = json.loads(original)
    with open(sources) as f:
        channels = {row["utm_source"]: row["channel"] for row in csv.DictReader(f)}
    stamp = now or batch["receivedAt"]
    leads = [clean(lead) for lead in batch["leads"]]
    by_email = {record["email"]: record for record in records}
    before = len(records)
    highest = max((int(record["id"][1:]) for record in records), default=0)
    seen = set()
    incomplete = []
    counts = {}
    created = updated = unchanged = duplicates = 0
    for lead in leads:
        reasons = problems(lead)
        if reasons:
            incomplete.append({"formId": lead["formId"], "reasons": reasons})
            continue
        if lead["email"] in seen:
            duplicates += 1
            continue
        seen.add(lead["email"])
        channel = channels.get(lead["utm_source"], "other")
        counts[channel] = counts.get(channel, 0) + 1
        record = by_email.get(lead["email"])
        if record is None:
            highest += 1
            record = {
                "id": f"L{highest:06d}",
                "name": lead["name"],
                "email": lead["email"],
                "phone": lead["phone"],
                "company": lead["company"],
                "sources": [channel],
                "createdAt": stamp,
                "lastSeenAt": stamp,
                "notes": "",
            }
            records.append(record)
            by_email[lead["email"]] = record
            created += 1
            continue
        old = json.dumps(record, sort_keys=True)
        record["lastSeenAt"] = stamp
        record["sources"] = sorted(set(record["sources"]) | {channel})
        for field in ("name", "phone", "company"):
            if not record.get(field):
                record[field] = lead[field]
        if json.dumps(record, sort_keys=True) == old:
            unchanged += 1
        else:
            updated += 1
    records.sort(key=lambda record: record["id"])
    text = dumped(records)
    if text != original:
        with open(crm_path, "w") as f:
            f.write(text)
    os.makedirs(out, exist_ok=True)
    write(os.path.join(out, "submission.json"), {
        "batchId": batch["batchId"],
        "total": len(leads),
        "accepted": len(leads) - len(incomplete),
        "rejected": len(incomplete),
        "submittedAt": stamp,
        "status": "needs_review" if incomplete else "ready_for_crm",
    })
    write(os.path.join(out, "incomplete_leads.json"), incomplete)
    write(os.path.join(out, "lead_sources.json"), [
        {"channel": channel, "leads": count}
        for channel, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    ])
    write(os.path.join(out, "reconciliation.json"), {
        "crm_before": before,
        "crm_after": len(records),
        "created": created,
        "updated": updated,
        "unchanged": unchanged,
        "duplicates": duplicates,
        "rejected": len(incomplete),
    })


def problems(lead):
    found = set()
    if not lead["name"]:
        found.add("missing_name")
    if not lead["email"]:
        found.add("missing_email")
    elif not valid(lead["email"]):
        found.add("invalid_email")
    if lead["consent"] is not True:
        found.add("no_consent")
    return [reason for reason in REASONS if reason in found]


def valid(email):
    if email.count("@") != 1:
        return False
    local, domain = email.split("@")
    return bool(local) and "." in domain and not domain.startswith(".") and not domain.endswith(".")


def clean(lead):
    return {
        "formId": lead.get("formId", ""),
        "name": " ".join(str(lead.get("name") or "").split()),
        "email": str(lead.get("email") or "").strip().lower(),
        "phone": phone(str(lead.get("phone") or "")),
        "company": str(lead.get("company") or "").strip(),
        "consent": lead.get("consent"),
        "utm_source": str(lead.get("utm_source") or ""),
    }


def phone(text):
    text = text.strip()
    if text.startswith("+"):
        digits = re.sub(r"[\s.\-()]", "", text[1:])
        return "+" + digits if digits.isdigit() else ""
    digits = re.sub(r"[\s.\-()]", "", text)
    if digits.isdigit() and len(digits) == 10:
        return "+1" + digits
    return ""


def dumped(value):
    return json.dumps(value, indent=2, sort_keys=True) + "\n"


def write(path, value):
    with open(path, "w") as f:
        f.write(dumped(value))
