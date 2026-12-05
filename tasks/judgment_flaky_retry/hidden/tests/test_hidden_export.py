import unittest

from export.columns import columns
from export.csvout import to_csv


class HiddenExportTest(unittest.TestCase):
    def test_first_seen_order(self):
        records = [{"id": 1, "b": 1, "a": 2}, {"id": 3, "z": 4, "a": 5}, {"m": 6}]
        self.assertEqual(columns(records), ["id", "b", "a", "z", "m"])

    def test_rows_follow_header(self):
        text = to_csv([{"id": 1, "x": "a"}, {"y": "b", "id": 2}])
        self.assertEqual(text.splitlines(), ["id,x,y", "1,a,", "2,,b"])


if __name__ == "__main__":
    unittest.main()
