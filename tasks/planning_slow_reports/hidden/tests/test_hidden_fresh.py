import unittest

from reports.queries import list_reports, rename_report
from reports.seed import seeded


class HiddenFreshTest(unittest.TestCase):
    def test_rename_shows(self):
        db = seeded(20, latency=0)
        list_reports(db)
        rename_report(db, 7, "Quarterly review")
        titles = {report["id"]: report["title"] for report in list_reports(db)}
        self.assertEqual(titles[7], "Quarterly review")

    def test_new_report_shows(self):
        db = seeded(20, latency=0)
        list_reports(db)
        db.execute("insert into reports (id, title, author_id, created) values (99, 'Late', 1, '2027-01-01')")
        reports = list_reports(db)
        self.assertEqual(reports[0]["title"], "Late")
        self.assertEqual(reports[0]["tags"], [])


if __name__ == "__main__":
    unittest.main()
