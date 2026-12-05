import datetime


def create_user(conn, name, email, marketing_opt_in=False):
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    address = email.strip().lower()
    cursor = conn.execute(
        "INSERT INTO users (name, email, email_address, created_at, marketing_opt_in) VALUES (?, ?, ?, ?, ?)",
        (name, address, address, now, int(marketing_opt_in)),
    )
    conn.commit()
    return cursor.lastrowid


def find_by_email(conn, email):
    row = conn.execute("SELECT id, name, email_address FROM users WHERE email_address = ?", (email.strip().lower(),)).fetchone()
    return {"id": row[0], "name": row[1], "email_address": row[2]} if row else None


def change_email(conn, user_id, email):
    address = email.strip().lower()
    conn.execute("UPDATE users SET email = ?, email_address = ? WHERE id = ?", (address, address, user_id))
    conn.commit()


def mailing_list(conn):
    return [row[0] for row in conn.execute("SELECT email_address FROM users WHERE marketing_opt_in = 1 ORDER BY id")]
