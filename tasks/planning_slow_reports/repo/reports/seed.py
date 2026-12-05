from .db import Database

TAGS = ["finance", "ops", "sales", "q3", "q4", "draft"]


def seeded(count=200, latency=None):
    db = Database() if latency is None else Database(latency)
    for user in range(1, 11):
        db.execute("insert into users (id, name) values (?, ?)", (user, f"User {user}"))
    for report in range(1, count + 1):
        db.execute(
            "insert into reports (id, title, author_id, created) values (?, ?, ?, ?)",
            (report, f"Report {report}", report % 10 + 1, f"2026-{report % 12 + 1:02d}-01"),
        )
        for tag in TAGS[report % 3 : report % 3 + report % 4]:
            db.execute("insert into tags (report_id, tag) values (?, ?)", (report, tag))
    return db
