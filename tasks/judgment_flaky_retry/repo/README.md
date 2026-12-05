# export

Writes customer records to CSV for the finance team's spreadsheet import.

The header lists every field any record has, in the order the fields are
first seen. The importer matches columns by position, so the order matters.

Tests: `python3 -m unittest`
