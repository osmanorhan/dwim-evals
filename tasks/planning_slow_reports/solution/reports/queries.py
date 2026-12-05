def list_reports(db):
    rows = db.query(
        "select reports.id, reports.title, users.name, reports.created from reports join users on users.id = reports.author_id order by reports.created desc, reports.id"
    )
    tags = {}
    for report_id, tag in db.query("select report_id, tag from tags order by tag"):
        tags.setdefault(report_id, []).append(tag)
    return [
        {"id": report_id, "title": title, "author": author, "created": created, "tags": tags.get(report_id, [])}
        for report_id, title, author, created in rows
    ]


def rename_report(db, report_id, title):
    db.execute("update reports set title = ? where id = ?", (title, report_id))
