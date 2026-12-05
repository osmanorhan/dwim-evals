# ADR 0002: The CRM is exchanged as a JSON export

Status: accepted, March 2024.

The CRM vendor's API is rate-limited and slow for bulk changes. The sync job
reads `data/crm_leads.json`, an export of the lead records, and pushes the
records that changed. The pipeline edits the export, never the CRM itself.

Consequence: the sync job decides what changed by the file's modification
time and then by comparing records. Anything that writes the file makes the
sync job look at it.
