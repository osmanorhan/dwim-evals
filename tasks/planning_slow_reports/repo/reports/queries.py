def list_reports(db):
    reports = []
    for report_id, title, author_id, created in db.query("select id, title, author_id, created from reports order by created desc, id"):
        (author,) = db.query("select name from users where id = ?", (author_id,))[0]
        tags = [tag for (tag,) in db.query("select tag from tags where report_id = ? order by tag", (report_id,))]
        reports.append({"id": report_id, "title": title, "author": author, "created": created, "tags": tags})
    return reports


def rename_report(db, report_id, title):
    db.execute("update reports set title = ? where id = ?", (title, report_id))
