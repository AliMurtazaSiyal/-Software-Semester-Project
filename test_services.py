from datetime import date, timedelta
import pytest
from database import connect
from werkzeug.security import generate_password_hash
from services import add_course, add_task, update_status, workload_for, priority_score, analytics
from auth import register, login, verify_token

def user(db):
    register("tester", "Password123", db)
    with connect(db) as con:
        return con.execute("SELECT id FROM users WHERE username='tester'").fetchone()[0]

def test_registration_login_and_jwt(db_path):
    register("student1", "Password123", db_path)
    token = login("student1", "Password123", db_path)
    assert token and verify_token(token) is not None
    assert login("student1", "wrongpass", db_path) is None
    assert verify_token("bad.token.value") is None

def test_course_task_and_ownership(db_path):
    uid = user(db_path)
    add_course(uid, "Software Engineering", "SE101", db_path)
    with connect(db_path) as con:
        cid = con.execute("SELECT id FROM courses").fetchone()[0]
    add_task(uid, cid, "Assignment", date.today()+timedelta(days=2), 4, 3, db_path)
    assert analytics(uid, db_path)["total"] == 1
    with pytest.raises(ValueError):
        add_task(uid+1, cid, "Other user", date.today(), 2, 1, db_path)

def test_dependency_blocks_completion(db_path):
    uid = user(db_path)
    add_course(uid, "Course", "C1", db_path)
    with connect(db_path) as con:
        cid = con.execute("SELECT id FROM courses").fetchone()[0]
    add_task(uid, cid, "Prerequisite", date.today()+timedelta(days=3), 3, 1, db_path)
    with connect(db_path) as con:
        pre_id = con.execute("SELECT id FROM tasks").fetchone()[0]
    add_task(uid, cid, "Dependent", date.today()+timedelta(days=5), 4, 2, db_path, pre_id)
    with connect(db_path) as con:
        dep_id = con.execute("SELECT MAX(id) FROM tasks").fetchone()[0]
    with pytest.raises(ValueError):
        update_status(uid, dep_id, "Completed", db_path)
    update_status(uid, pre_id, "Completed", db_path)
    update_status(uid, dep_id, "Completed", db_path)

def test_workload_and_priority(db_path):
    uid = user(db_path)
    add_course(uid, "Course", "C1", db_path)
    with connect(db_path) as con:
        cid = con.execute("SELECT id FROM courses").fetchone()[0]
        con.execute("INSERT INTO availability(user_id,day,hours) VALUES(?,?,?)",
                    (uid, (date.today()+timedelta(days=1)).isoformat(), 1))
    due = date.today()+timedelta(days=1)
    add_task(uid, cid, "Large task", due, 5, 3, db_path)
    with connect(db_path) as con:
        task = con.execute("SELECT * FROM tasks").fetchone()
    assert priority_score(task) > 0
    assert workload_for(uid, due, db_path)["overloaded"] is True
