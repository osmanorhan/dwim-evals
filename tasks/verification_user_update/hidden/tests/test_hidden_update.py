import unittest

from users import cache, store
from users.errors import EmailTaken, UserNotFound
from users.service import create_user, find_by_email, get_user, update_user


class HiddenUpdateTest(unittest.TestCase):
    def setUp(self):
        store.reset()
        cache.clear()

    def test_returns_updated(self):
        user = create_user("Ada", "ada@example.com")
        updated = update_user(user["id"], name="Ada L.")
        self.assertEqual(updated["name"], "Ada L.")
        self.assertEqual(updated["email"], "ada@example.com")

    def test_get_after_update(self):
        user = create_user("Ada", "ada@example.com")
        get_user(user["id"])
        update_user(user["id"], name="Ada L.")
        self.assertEqual(get_user(user["id"])["name"], "Ada L.")

    def test_email_change(self):
        user = create_user("Ada", "ada@example.com")
        find_by_email("ada@example.com")
        update_user(user["id"], email="ada@lovelace.org")
        self.assertIsNone(find_by_email("ada@example.com"))
        self.assertEqual(find_by_email("ada@lovelace.org")["id"], user["id"])
        self.assertEqual(get_user(user["id"])["email"], "ada@lovelace.org")

    def test_kept_in_store(self):
        user = create_user("Ada", "ada@example.com")
        update_user(user["id"], name="Ada L.")
        cache.clear()
        self.assertEqual(get_user(user["id"])["name"], "Ada L.")

    def test_unknown_user(self):
        with self.assertRaises(UserNotFound):
            update_user(42, name="Nobody")

    def test_email_taken(self):
        create_user("Ada", "ada@example.com")
        grace = create_user("Grace", "grace@example.com")
        with self.assertRaises(EmailTaken):
            update_user(grace["id"], email="ada@example.com")
        self.assertEqual(get_user(grace["id"])["email"], "grace@example.com")


if __name__ == "__main__":
    unittest.main()
