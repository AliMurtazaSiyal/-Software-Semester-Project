
"""Business rules for tasks, workload, dependencies and scheduling."""

from datetime import date, timedelta
from database import connect
import streamlit.components.v1 as components

def add_course(user_id, name, code, db_path):
    with connect(db_path) as con:
        con.execute(
            "INSERT INTO courses(user_id,name,code) VALUES(?,?,?)",
            (user_id, name.strip(), code.strip())
        )


def courses_for(user_id, db_path):
    with connect(db_path) as con:
        return con.execute(
            "SELECT * FROM courses WHERE user_id=? ORDER BY name",
            (user_id,)
        ).fetchall()


def add_task(user_id, course_id, title, due_date,
             importance, effort, db_path, prerequisite_id=None):

    if not 1 <= int(importance) <= 5 or float(effort) < 0:
        raise ValueError("Importance must be 1-5 and effort cannot be negative.")

    with connect(db_path) as con:
        owned = con.execute(
            "SELECT id FROM courses WHERE id=? AND user_id=?",
            (course_id, user_id)
        ).fetchone()

        if not owned:
            raise ValueError("Course not found for this user.")

        if prerequisite_id is not None:
            pre = con.execute(
                "SELECT id FROM tasks WHERE id=? AND user_id=?",
                (prerequisite_id, user_id)
            ).fetchone()

            if not pre:
                raise ValueError("Prerequisite not found for this user.")

        con.execute("""
            INSERT INTO tasks(
                user_id, course_id, title, due_date,
                importance, effort, prerequisite_id
            )
            VALUES(?,?,?,?,?,?,?)
        """, (
            user_id, course_id, title.strip(), str(due_date),
            int(importance), float(effort), prerequisite_id
        ))


def tasks_for(user_id, db_path):
    with connect(db_path) as con:
        return con.execute("""
            SELECT t.*, c.name AS course_name,
                   c.code AS course_code
            FROM tasks t
            JOIN courses c ON c.id=t.course_id
            WHERE t.user_id=?
            ORDER BY t.due_date
        """, (user_id,)).fetchall()


def check_prerequisites(user_id, task_id, db_path):
    """Check whether all prerequisite tasks are completed."""

    with connect(db_path) as con:
        task = con.execute(
            "SELECT prerequisite_id FROM tasks WHERE id=? AND user_id=?",
            (task_id, user_id)
        ).fetchone()

        if not task:
            raise ValueError("Task not found.")

        prerequisite_id = task["prerequisite_id"]
        visited = {task_id}

        while prerequisite_id is not None:

            if prerequisite_id in visited:
                raise ValueError("Circular task dependency detected.")

            visited.add(prerequisite_id)

            prerequisite = con.execute("""
                SELECT id, status, prerequisite_id
                FROM tasks
                WHERE id=? AND user_id=?
            """, (prerequisite_id, user_id)).fetchone()

            if not prerequisite:
                raise ValueError("Prerequisite task not found.")

            if prerequisite["status"] != "Completed":
                raise ValueError(
                    "Complete the prerequisite task first."
                )

            prerequisite_id = prerequisite["prerequisite_id"]

    return True


def update_status(user_id, task_id, status, db_path):

    if status not in ("Pending", "In Progress", "Completed"):
        raise ValueError("Invalid status.")

    if status in ("In Progress", "Completed"):
        check_prerequisites(user_id, task_id, db_path)

    with connect(db_path) as con:
        task = con.execute(
            "SELECT id FROM tasks WHERE id=? AND user_id=?",
            (task_id, user_id)
        ).fetchone()

        if not task:
            raise ValueError("Task not found.")

        con.execute(
            "UPDATE tasks SET status=? WHERE id=? AND user_id=?",
            (status, task_id, user_id)
        )


def delete_task(user_id, task_id, db_path):
    with connect(db_path) as con:
        con.execute(
            "DELETE FROM tasks WHERE id=? AND user_id=?",
            (task_id, user_id)
        )


def priority_score(task, today=None):
    today = today or date.today()
    due = date.fromisoformat(task["due_date"])
    days_left = max((due - today).days, 0)

    urgency = 10 / (days_left + 1)
    importance = int(task["importance"])
    effort = float(task["effort"])

    return round(
        (urgency * 2) + (importance * 2) - (effort * 0.25),
        2
    )


def workload_for(user_id, day, db_path):
    with connect(db_path) as con:
        rows = con.execute("""
            SELECT COALESCE(SUM(effort),0) total
            FROM tasks
            WHERE user_id=? AND due_date=? AND status!='Completed'
        """, (user_id, str(day))).fetchone()

        cap = con.execute("""
            SELECT hours FROM availability
            WHERE user_id=? AND day=?
        """, (user_id, str(day))).fetchone()

    total = float(rows["total"])
    capacity = float(cap["hours"]) if cap else 0.0

    return {
        "total": total,
        "capacity": capacity,
        "overloaded": total > capacity
    }


def conflicts(user_id, db_path):
    tasks = tasks_for(user_id, db_path)
    result = []
    by_day = {}

    for t in tasks:
        if t["status"] != "Completed":
            by_day.setdefault(t["due_date"], []).append(t)

            if date.fromisoformat(t["due_date"]) < date.today():
                result.append(
                    f"Overdue: {t['title']} ({t['due_date']})"
                )

    for day, items in by_day.items():
        if len(items) > 1:
            result.append(
                f"Multiple deadlines: {len(items)} tasks due on {day}"
            )

        wl = workload_for(user_id, day, db_path)

        if wl["overloaded"]:
            result.append(
                f"Capacity exceeded on {day}: "
                f"{wl['total']}h planned / {wl['capacity']}h available"
            )

    return result


def generate_schedule(user_id, start_day, days, db_path):
    tasks = [
        t for t in tasks_for(user_id, db_path)
        if t["status"] != "Completed"
    ]

    tasks.sort(
        key=lambda t: priority_score(t),
        reverse=True
    )

    schedule = {}
    unscheduled = []

    remaining_effort = {
        t["id"]: float(t["effort"]) for t in tasks
    }

    with connect(db_path) as con:
        capacities = {
            r["day"]: float(r["hours"])
            for r in con.execute(
                "SELECT day,hours FROM availability WHERE user_id=?",
                (user_id,)
            ).fetchall()
        }

    for offset in range(days):
        day = (start_day + timedelta(days=offset)).isoformat()
        remaining_capacity = capacities.get(day, 0.0)
        schedule[day] = []

        for task in tasks:
            tid = task["id"]

            if remaining_effort[tid] <= 0 or task["due_date"] < day:
                continue

            prerequisite = task["prerequisite_id"]

            if prerequisite is not None:
                with connect(db_path) as con:
                    pre = con.execute("""
                        SELECT status FROM tasks
                        WHERE id=? AND user_id=?
                    """, (prerequisite, user_id)).fetchone()

                if not pre or pre["status"] != "Completed":
                    continue

            if remaining_capacity > 0:
                allocation = min(
                    remaining_effort[tid],
                    remaining_capacity
                )

                schedule[day].append(
                    (task["title"], round(allocation, 2))
                )

                remaining_effort[tid] = round(
                    remaining_effort[tid] - allocation, 2
                )

                remaining_capacity = round(
                    remaining_capacity - allocation, 2
                )

    for task in tasks:
        if remaining_effort[task["id"]] > 0:
            unscheduled.append(task["title"])

    return schedule, unscheduled


def analytics(user_id, db_path):
    tasks = tasks_for(user_id, db_path)

    total = len(tasks)
    completed = sum(
        t["status"] == "Completed" for t in tasks
    )

    overdue = sum(
        t["status"] != "Completed"
        and date.fromisoformat(t["due_date"]) < date.today()
        for t in tasks
    )

    remaining = sum(
        float(t["effort"])
        for t in tasks
        if t["status"] != "Completed"
    )

    return {
        "total": total,
        "completed": completed,
        "pending": total - completed,
        "overdue": overdue,
        "remaining_hours": round(remaining, 2),
        "completion_pct": round(
            completed / total * 100, 1
        ) if total else 0
    }
