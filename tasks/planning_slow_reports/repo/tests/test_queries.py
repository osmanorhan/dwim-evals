import unittest

from reports.queries import list_reports
from reports.seed import seeded


class QueriesTest(unittest.TestCase):
    def test_lists_every_report(self):
        reports = list_reports(seeded(12, latency=0))
        self.assertEqual(len(reports), 12)

    def test_report_fields(self):
        reports = {report["id"]: report for report in list_reports(seeded(12, latency=0))}
        self.assertEqual(reports[7], {"id": 7, "title": "Report 7", "author": "User 8", "created": "2026-08-01", "tags": ["ops", "q3", "sales"]})
        self.assertEqual(reports[4]["tags"], [])

    def test_newest_first(self):
        created = [report["created"] for report in list_reports(seeded(12, latency=0))]
        self.assertEqual(created, sorted(created, reverse=True))


if __name__ == "__main__":
    unittest.main()
