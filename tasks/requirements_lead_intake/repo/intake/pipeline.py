import datetime
import json
import os
import re

from intake import crm

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+$")


def submit(batch_path, crm_path="data/crm_leads.json", sources="data/sources.csv", out="out", now=None):
    with open(batch_path) as f:
        batch = json.load(f)
    records = crm.load(crm_path)
    leads = [clean(lead) for lead in batch["leads"]]
    batch["leads"] = leads
    with open(batch_path, "w") as f:
        json.dump(batch, f, indent=2)
    stamp = now or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    known = crm.by_email(records)
    accepted, rejected = [], []
    for lead in leads:
        if lead["name"] and EMAIL.match(lead["email"]) and lead.get("consent", True):
            accepted.append(lead)
        else:
            rejected.append(lead)
    for lead in accepted:
        record = known.get(lead["email"])
        if record:
            crm.touch(record, stamp, "web")
        else:
            record = crm.new_record(lead, records, stamp, "web")
            records.append(record)
            known[lead["email"]] = record
    crm.save(records, crm_path)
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
