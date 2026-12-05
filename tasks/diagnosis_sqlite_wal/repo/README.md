# stockroom

The stock database for the warehouse app, `inventory.db` (SQLite, WAL mode),
and the tools around it.

- `tools/backup.py`: the nightly backup
- `restore/`: the last backup, restored from the backup server
