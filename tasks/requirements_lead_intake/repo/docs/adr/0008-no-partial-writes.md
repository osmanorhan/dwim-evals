# ADR 0008: Report files are written after the CRM

Status: accepted, October 2025.

If the pipeline stops halfway, the report files must not describe a CRM
that was never written. The pipeline decides everything first, writes the
CRM export if it needs writing, and then writes the report files.
