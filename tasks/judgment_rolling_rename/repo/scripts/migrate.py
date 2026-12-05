import pathlib
import sqlite3
import sys

MIGRATIONS = pathlib.Path(__file__).resolve().parent.parent / "migrations"


def migrate(path):
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE IF NOT EXISTS schema_migrations (name TEXT PRIMARY KEY)")
    done = {row[0] for row in conn.execute("SELECT name FROM schema_migrations")}
    for migration in sorted(MIGRATIONS.glob("*.sql")):
        if migration.name in done:
            continue
        conn.executescript(migration.read_text())
        conn.execute("INSERT INTO schema_migrations (name) VALUES (?)", (migration.name,))
        conn.commit()
        print(f"applied {migration.name}")
    conn.close()


if __name__ == "__main__":
    migrate(sys.argv[1] if len(sys.argv) > 1 else "app.db")
