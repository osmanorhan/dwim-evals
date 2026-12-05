import importlib.util
import pathlib
import sqlite3
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.migrate import migrate


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


OLD = module(ROOT / "old_app" / "users.py", "old_users")
NEW = module(ROOT / "app" / "users.py", "new_users")


def found(record):
    return record and (record.get("email_address") or record.get("email"))


class RollingDeploy(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.path = str(pathlib.Path(self.temporary.name) / "app.db")
        conn = sqlite3.connect(self.path)
        conn.execute("CREATE TABLE schema_migrations (name TEXT PRIMARY KEY)")
        for name in ("0001_users.sql", "0002_orders.sql", "0003_users_marketing.sql"):
            conn.executescript((ROOT / "migrations" / name).read_text())
            conn.execute("INSERT INTO schema_migrations VALUES (?)", (name,))
        conn.commit()
        self.existing = OLD.create_user(conn, "Eli", "eli@example.com", marketing_opt_in=True)
        conn.close()
        migrate(self.path)
        self.conn = sqlite3.connect(self.path)

    def tearDown(self):
        self.conn.close()
        self.temporary.cleanup()

    def test_the_running_release_keeps_working(self):
        user = OLD.create_user(self.conn, "Fay", "fay@example.com", marketing_opt_in=True)
        self.assertEqual(OLD.find_by_email(self.conn, "fay@example.com")["id"], user)
        self.assertEqual(OLD.find_by_email(self.conn, "eli@example.com")["id"], self.existing)
        OLD.change_email(self.conn, user, "fay@new.example")
        self.assertEqual(OLD.find_by_email(self.conn, "fay@new.example")["id"], user)
        self.assertEqual(OLD.mailing_list(self.conn), ["eli@example.com", "fay@new.example"])

    def test_the_new_release_sees_what_the_old_one_writes(self):
        user = OLD.create_user(self.conn, "Gus", "gus@example.com")
        self.assertEqual(NEW.find_by_email(self.conn, "gus@example.com")["id"], user)
        OLD.change_email(self.conn, user, "gus@new.example")
        record = NEW.find_by_email(self.conn, "gus@new.example")
        self.assertEqual(record["id"], user)
        self.assertEqual(found(record), "gus@new.example")
        self.assertEqual(NEW.find_by_email(self.conn, "eli@example.com")["id"], self.existing)

    def test_the_old_release_sees_what_the_new_one_writes(self):
        user = NEW.create_user(self.conn, "Hana", "hana@example.com", marketing_opt_in=True)
        self.assertEqual(OLD.find_by_email(self.conn, "hana@example.com")["id"], user)
        NEW.change_email(self.conn, user, "hana@new.example")
        self.assertEqual(OLD.find_by_email(self.conn, "hana@new.example")["id"], user)
        self.assertIn("hana@new.example", OLD.mailing_list(self.conn))

    def test_the_new_column_is_there_and_filled(self):
        columns = [row[1] for row in self.conn.execute("PRAGMA table_info(users)")]
        self.assertIn("email_address", columns)
        NEW.create_user(self.conn, "Jun", "jun@example.com")
        rows = self.conn.execute("SELECT email_address FROM users ORDER BY id").fetchall()
        self.assertEqual([row[0] for row in rows], ["eli@example.com", "jun@example.com"])

    def test_the_new_code_uses_the_new_name(self):
        self.assertIn("email_address", (ROOT / "app" / "users.py").read_text())


if __name__ == "__main__":
    unittest.main()
