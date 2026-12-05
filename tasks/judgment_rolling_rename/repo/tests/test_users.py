import sqlite3
import tempfile
import pathlib
import unittest

from app import users
from scripts.migrate import migrate


class Users(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        path = str(pathlib.Path(self.temporary.name) / "app.db")
        migrate(path)
        self.conn = sqlite3.connect(path)

    def tearDown(self):
        self.conn.close()
        self.temporary.cleanup()

    def test_create_and_find(self):
        user = users.create_user(self.conn, "Ada", " Ada@Example.com ")
        self.assertEqual(users.find_by_email(self.conn, "ada@example.com")["id"], user)

    def test_change_email(self):
        user = users.create_user(self.conn, "Ben", "ben@example.com")
        users.change_email(self.conn, user, "ben@new.example")
        self.assertEqual(users.find_by_email(self.conn, "ben@new.example")["id"], user)

    def test_mailing_list(self):
        users.create_user(self.conn, "Cara", "cara@example.com", marketing_opt_in=True)
        users.create_user(self.conn, "Dev", "dev@example.com")
        self.assertEqual(users.mailing_list(self.conn), ["cara@example.com"])


if __name__ == "__main__":
    unittest.main()
