import unittest

from users import cache, store
from users.errors import EmailTaken, UserNotFound
from users.service import create_user, delete_user, find_by_email, get_user


class ServiceTest(unittest.TestCase):
    def setUp(self):
        store.reset()
        cache.clear()

    def test_create_and_get(self):
        user = create_user("Ada", "ada@example.com")
        self.assertEqual(get_user(user["id"])["name"], "Ada")

    def test_email_is_unique(self):
        create_user("Ada", "ada@example.com")
        with self.assertRaises(EmailTaken):
            create_user("Other Ada", "ada@example.com")

    def test_delete(self):
        user = create_user("Ada", "ada@example.com")
        delete_user(user["id"])
        with self.assertRaises(UserNotFound):
            get_user(user["id"])
        self.assertIsNone(find_by_email("ada@example.com"))


if __name__ == "__main__":
    unittest.main()
