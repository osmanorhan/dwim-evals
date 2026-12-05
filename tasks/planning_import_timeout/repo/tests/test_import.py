import unittest

from importer.clean import dedupe, normalized
from importer.merge import merge_contacts


def row(email, name="A", phone="", tags=""):
    return normalized({"email": email, "name": name, "phone": phone, "tags": tags})


class ImportTest(unittest.TestCase):
    def test_first_duplicate_wins(self):
        rows = dedupe([row("a@x.com", "First"), row("A@x.com ", "Second"), row("b@x.com")])
        self.assertEqual([r["name"] for r in rows], ["First", "A"])

    def test_merge(self):
        existing = [{"email": "a@x.com", "name": "Old", "phone": "1", "tags": ["old"]}]
        merged = merge_contacts(existing, [row("a@x.com", "New", "", "vip")])
        self.assertEqual(merged, [{"email": "a@x.com", "name": "New", "phone": "1", "tags": ["old", "vip"]}])


if __name__ == "__main__":
    unittest.main()
