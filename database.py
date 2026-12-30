"""SQLite persistence and database initialization."""
import os
import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash

DEFAULT_DB = os.environ.get("PLANNER_DB", str(Path(__file__).parent / "data" / "planner.db"))

def connect(db_path=DEFAULT_DB):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con

def init_db(db_path=DEFAULT_DB, seed=True):
    with connect(db_path) as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'student'
        );
        CREATE TABLE IF NOT EXISTS courses(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            name TEXT NOT NULL,
            code TEXT NOT NULL,
            UNIQUE(user_id, code)
        );
        CREATE TABLE IF NOT EXISTS tasks(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
            title TEXT NOT NULL,
            due_date TEXT NOT NULL,
            importance INTEGER NOT NULL CHECK(importance BETWEEN 1 AND 5),
            effort REAL NOT NULL CHECK(effort >= 0),
            status TEXT NOT NULL DEFAULT 'Pending',
            prerequisite_id INTEGER REFERENCES tasks(id) ON DELETE SET NULL
        );
        CREATE TABLE IF NOT EXISTS availability(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            day TEXT NOT NULL,
            hours REAL NOT NULL CHECK(hours >= 0),
            UNIQUE(user_id, day)
        );
        """)
        if seed:
            count = con.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            if count == 0:
                demo_users = [("demo1", generate_password_hash("Demo123!")),
                              ("demo2", generate_password_hash("Demo123!"))]
                con.executemany("INSERT INTO users(username,password_hash) VALUES(?,?)", demo_users)
                for uid, prefix in [(1, "Ayesha"), (2, "Hamza")]:
                    for c in range(1, 7):
                        code = f"CS{uid}{c:02d}"
                        cur = con.execute("INSERT INTO courses(user_id,name,code) VALUES(?,?,?)",
                                          (uid, f"{prefix} Course {c}", code))
                        cid = cur.lastrowid
                        for t in range(1, 9):
                            due = f"2027-01-{min(10+t,28):02d}"
                            con.execute("""INSERT INTO tasks
                                (user_id,course_id,title,due_date,importance,effort,status)
                                VALUES(?,?,?,?,?,?,?)""",
                                (uid, cid, f"Task {t} - {prefix} {code}", due,
                                 (t % 5) + 1, float((t % 4) + 1),
                                 "Completed" if t == 1 else "Pending"))
                    for day in ["2027-01-05","2027-01-06","2027-01-07","2027-01-08","2027-01-09"]:
                        con.execute("INSERT INTO availability(user_id,day,hours) VALUES(?,?,?)",
                                    (uid, day, 3.0))
    return db_path
