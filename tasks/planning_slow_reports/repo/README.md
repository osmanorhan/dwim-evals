# reports

The data behind the reports page.

- `reports/db.py`: the SQLite connection, which counts queries and makes
  each one take as long as it does on the production database
- `reports/queries.py`: what the pages ask for
- `reports/seed.py`: fills a database with sample reports
- `scripts/profile_reports.py`: times the reports page

Tests: `python3 -m unittest`
