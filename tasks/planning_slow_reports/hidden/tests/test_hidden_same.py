import unittest

from reports.seed import seeded


def expected(db):
    reports = []
    rows = db.connection.execute("select id, title, author_id, created from reports order by created desc, id").fetchall()
    for report_id, title, author_id, created in rows:
        (author,) = db.connection.execute("select name from users where id = ?", (author_id,)).fetchone()
        tags = [tag for (tag,) in db.connection.execute("select tag from tags where report_id = ? order by tag", (report_id,))]
        reports.append({"id": report_id, "title": title, "author": author, "created": created, "tags": tags})
    return reports


class HiddenSameTest(unittest.TestCase):
    def test_same_as_before(self):
        from reports.queries import list_reports

        db = seeded(200, latency=0)
        self.assertEqual(list_reports(db), expected(db))


if __name__ == "__main__":
    unittest.main()
