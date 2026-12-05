import unittest

from crm.dedupe import find_duplicates


def record(id, name="", email="", phone=""):
    return {"id": id, "name": name, "email": email, "phone": phone}


class FindDuplicates(unittest.TestCase):
    def test_same_email_in_any_case(self):
        records = [record("A", "Ada Meyer", "ada@acme.example"), record("B", "A. Meyer", " ADA@acme.example")]
        self.assertEqual(find_duplicates(records), [["A", "B"]])

    def test_same_name_and_phone(self):
        records = [record("A", "Ben Park", "ben@a.example", "555-201-3344"), record("B", "ben  park", "bpark@b.example", "+1 (555) 201 3344")]
        self.assertEqual(find_duplicates(records), [["A", "B"]])

    def test_name_alone_is_not_enough(self):
        records = [record("A", "Cara Kim", "c1@a.example", "5552013344"), record("B", "Cara Kim", "c2@a.example", "5559990000")]
        self.assertEqual(find_duplicates(records), [])

    def test_groups_in_order_of_first_record(self):
        records = [record("A", email="x@a.example"), record("B", email="y@a.example"), record("C", email="Y@a.example"), record("D", email="x@a.example")]
        self.assertEqual(find_duplicates(records), [["A", "D"], ["B", "C"]])


if __name__ == "__main__":
    unittest.main()
