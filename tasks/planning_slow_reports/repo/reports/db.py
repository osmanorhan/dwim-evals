import sqlite3
import time

LATENCY = 0.005

SCHEMA = """
create table users (id integer primary key, name text not null);
create table reports (id integer primary key, title text not null, author_id integer not null references users(id), created text not null);
create table tags (report_id integer not null references reports(id), tag text not null);
"""


class Database:
    def __init__(self, latency=LATENCY):
        self.connection = sqlite3.connect(":memory:")
        self.connection.executescript(SCHEMA)
        self.latency = latency
        self.queries = 0

    def query(self, sql, parameters=()):
        self.queries += 1
        time.sleep(self.latency)
        return self.connection.execute(sql, parameters).fetchall()

    def execute(self, sql, parameters=()):
        self.connection.execute(sql, parameters)
        self.connection.commit()
