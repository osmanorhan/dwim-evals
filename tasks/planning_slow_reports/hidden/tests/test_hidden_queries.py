import unittest

from reports.queries import list_reports
from reports.seed import seeded


class HiddenQueriesTest(unittest.TestCase):
    def test_first_view_is_few_queries(self):
        db = seeded(200, latency=0)
        db.queries = 0
        self.assertEqual(len(list_reports(db)), 200)
        self.assertLessEqual(db.queries, 5)


if __name__ == "__main__":
    unittest.main()
