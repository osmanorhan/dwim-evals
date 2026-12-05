# importer

Imports a customer's contacts CSV into their address book: cleans the rows,
drops duplicate emails (the first row wins), and merges with the contacts
they already have (the upload wins for name and phone, tags are combined).

    python3 -m importer.run data/contacts.csv

Tests: `python3 -m unittest`
