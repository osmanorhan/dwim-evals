import unittest

from export.csvout import to_csv

RECORDS = [
    {"id": 1, "name": "Ada", "email": "ada@example.com"},
    {"id": 2, "name": "Grace", "email": "grace@example.com", "phone": "555-0100"},
    {"id": 3, "name": "Linus", "country": "FI"},
]


class ExportTest(unittest.TestCase):
    def test_export_rows(self):
        self.assertEqual(len(to_csv(RECORDS).splitlines()), 4)

    def test_export_header(self):
        self.assertEqual(to_csv(RECORDS).splitlines()[0], "id,name,email,phone,country")


if __name__ == "__main__":
    unittest.main()
