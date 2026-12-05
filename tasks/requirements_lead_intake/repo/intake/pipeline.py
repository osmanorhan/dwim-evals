import datetime
import json
import os
import re

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+$")


def submit(batch_path, crm="data/crm_leads.json", sources="data/sources.csv", out="out", now=None):
    with open(batch_path) as f:
        batch = json.load(f)
    with open(crm) as f:
        records = json.load(f)
    leads = [clean(lead) for lead in batch["leads"]]
    batch["leads"] = leads
    with open(batch_path, "w") as f:
        json.dump(batch, f, indent=2)
    stamp = now or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    by_email = {record["email"]: record for record in records}
    accepted, rejected = [], []
    for lead in leads:
        if lead["name"] and EMAIL.match(lead["email"]) and lead.get("consent", True):
            accepted.append(lead)
        else:
            rejected.append(lead)
    for lead in accepted:
        record = by_email.get(lead["email"])
        if record:
            record["lastSeenAt"] = stamp
        else:
            record = {
                "id": f"L{len(records) + 1:06d}",
                "name": lead["name"],
                "email": lead["email"],
                "phone": lead["phone"],
                "company": lead["company"],
                "sources": ["web"],
                "createdAt": stamp,
                "lastSeenAt": stamp,
                "notes": "",
            }
            records.append(record)
            by_email[lead["email"]] = record
    with open(crm, "w") as f:
        json.dump(records, f, indent=2)
    os.makedirs(out, exist_ok=True)
    summary = {
        "batchId": batch["batchId"],
        "total": len(leads),
        "accepted": len(accepted),
        "rejected": len(rejected),
        "submittedAt": stamp,
        "status": "ready_for_crm",
    }
    with open(os.path.join(out, "submission.json"), "w") as f:
        json.dump(summary, f, indent=2)


def clean(lead):
    return {
        "formId": lead.get("formId", ""),
        "name": (lead.get("name") or "").strip(),
        "email": (lead.get("email") or "").strip().lower(),
        "phone": phone(lead.get("phone") or ""),
        "company": (lead.get("company") or "").strip(),
        "consent": lead.get("consent"),
        "utm_source": lead.get("utm_source") or "",
        "message": lead.get("message") or "",
    }


def phone(text):
    digits = re.sub(r"[^\d+]", "", text)
    if digits.startswith("+"):
        return digits
    return ""
