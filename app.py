
"""Smart Academic Workload Planner"""

import os
import time
import streamlit as st

from datetime import date, timedelta

from database import init_db
from auth import register, login, verify_token

from services import (
    add_course,
    courses_for,
    add_task,
    tasks_for,
    update_status,
    delete_task,
    priority_score,
    workload_for,
    conflicts,
    generate_schedule,
    analytics
)


# CONFIGURATION
DB = os.environ.get("PLANNER_DB", "data/planner.db")
IDLE_TIMEOUT = 20

st.set_page_config(
    page_title="Smart Academic Workload Planner",
    page_icon="📚",
    layout="wide"
)

init_db(DB)


# LOGOUT FUNCTION
def logout():
    st.session_state.pop("token", None)
    st.session_state.pop("user_id", None)
    st.session_state.pop("login_time", None)
    st.rerun()


# BROWSER ACTIVITY TRACKER
def activity_tracker():

    activity_html = f"""
    <script>
    const parentWindow = window.parent;

    if (!parentWindow.plannerActivityStarted) {{

        parentWindow.plannerLastActivity = Date.now();

        const updateActivity = () => {{
            parentWindow.plannerLastActivity = Date.now();
        }};

        [
            'mousemove',
            'mousedown',
            'keydown',
            'click',
            'scroll',
            'wheel',
            'touchstart',
            'pointerdown'
        ].forEach(eventName => {{

            parentWindow.document.addEventListener(
                eventName,
                updateActivity,
                true
            );

        }});

        parentWindow.plannerActivityStarted = true;
    }}

    if (!parentWindow.plannerLogoutChecker) {{

        parentWindow.plannerLogoutChecker = true;

        parentWindow.plannerLogoutInterval = setInterval(() => {{

            const last = parentWindow.plannerLastActivity;

            if (
                last &&
                Date.now() - last >= {IDLE_TIMEOUT * 1000}
            ) {{

                const currentURL = new URL(
                    parentWindow.location.href
                );

                currentURL.searchParams.set(
                    "idle_logout",
                    "1"
                );

                parentWindow.location.replace(
                    currentURL.toString()
                );

            }}

        }}, 500);

    }}
    </script>
    """

    st.iframe(activity_html, height=0)


# CHECK AUTOMATIC LOGOUT REQUEST
if st.query_params.get("idle_logout") == "1":

    st.session_state.pop("token", None)
    st.session_state.pop("user_id", None)
    st.session_state.pop("login_time", None)

    st.session_state["idle_logged_out"] = True

    st.query_params.clear()

    st.rerun()


# LOGIN AND REGISTER
def auth_screen():

    st.title("📚 Smart Academic Workload Planner")

    st.caption(
        "Plan courses, prioritize tasks and manage your study time."
    )

    if st.session_state.pop("idle_logged_out", False):

        st.warning(
            "You were logged out because of 20 seconds of inactivity."
        )

    tab1, tab2 = st.tabs(["Login", "Create Account"])

    with tab1:

        with st.form("login_form"):

            username = st.text_input("Username")

            password = st.text_input(
                "Password",
                type="password"
            )

            submitted = st.form_submit_button("Login")

        if submitted:

            token = login(username, password, DB)

            if token:

                st.session_state.token = token

                st.session_state.user_id = verify_token(token)

                st.session_state.login_time = time.time()

                st.success("Login successful!")

                st.rerun()

            else:

                st.error("Invalid username or password.")

    with tab2:

        with st.form("register_form"):

            new_user = st.text_input("Choose Username")

            new_pass = st.text_input(
                "Choose Password (8+ characters)",
                type="password"
            )

            confirm = st.text_input(
                "Confirm Password",
                type="password"
            )

            submitted = st.form_submit_button("Register")

        if submitted:

            if new_pass != confirm:

                st.error("Passwords do not match.")

            else:

                try:

                    register(new_user, new_pass, DB)

                    st.success(
                        "Account created. You can now log in."
                    )

                except ValueError as e:

                    st.error(str(e))


# MAIN APPLICATION
def main_app(uid):

    activity_tracker()

    st.sidebar.title("📚 Planner Menu")

    st.sidebar.caption("Project Team")

    st.sidebar.caption("Adil — 2412201")

    st.sidebar.caption("Ali Murtaza Siyal — 2412109")

    st.sidebar.caption("Muhammad Saleh — 2412132")

    page = st.sidebar.radio(
        "Go to",
        [
            "Dashboard",
            "Courses",
            "Tasks",
            "Workload & Schedule",
            "Analytics"
        ]
    )

    st.sidebar.button(
        "Logout",
        on_click=logout
    )

    st.title(page)


    # DASHBOARD
    if page == "Dashboard":

        data = analytics(uid, DB)

        cols = st.columns(4)

        cols[0].metric(
            "Total Tasks",
            data["total"]
        )

        cols[1].metric(
            "Completed",
            data["completed"]
        )

        cols[2].metric(
            "Overdue",
            data["overdue"]
        )

        cols[3].metric(
            "Completion",
            f'{data["completion_pct"]}%'
        )

        st.info(
            f'Remaining estimated workload: '
            f'{data["remaining_hours"]} hours'
        )

        st.subheader("Upcoming Tasks")

        rows = tasks_for(uid, DB)

        for t in rows[:8]:

            st.write(
                f'**{t["title"]}** · '
                f'{t["course_code"]} · '
                f'Due {t["due_date"]} · '
                f'{t["status"]}'
            )


    # COURSES
    elif page == "Courses":

        st.subheader("Add Course")

        with st.form("course"):

            name = st.text_input("Course Name")

            code = st.text_input("Course Code")

            ok = st.form_submit_button("Add Course")

        if ok:

            try:

                add_course(uid, name, code, DB)

                st.success("Course added successfully.")

                st.rerun()

            except Exception as e:

                st.error(str(e))

        st.subheader("Your Courses")

        for c in courses_for(uid, DB):

            st.write(
                f'**{c["code"]}** — {c["name"]}'
            )


    # TASKS
    elif page == "Tasks":

        cs = [
            dict(c)
            for c in courses_for(uid, DB)
        ]

        existing = [
            dict(t)
            for t in tasks_for(uid, DB)
        ]

        if not cs:

            st.warning("Please add a course first.")

        else:

            st.subheader("Add New Task")

            # PREREQUISITE OPTIONS
            prereq_options = [None] + existing

            def prerequisite_label(task):

                if task is None:

                    return "No Prerequisite"

                return (
                    f'{task["title"]} '
                    f'(ID: {task["id"]}) '
                    f'— {task["status"]}'
                )

            with st.form("task"):

                c = st.selectbox(
                    "Course",
                    cs,
                    format_func=lambda x:
                    f'{x["code"]} — {x["name"]}'
                )

                title = st.text_input("Task Title")

                due = st.date_input(
                    "Deadline",
                    value=date.today() + timedelta(days=7)
                )

                importance = st.slider(
                    "Importance",
                    1,
                    5,
                    3
                )

                effort = st.number_input(
                    "Estimated Effort (Hours)",
                    min_value=0.0,
                    value=2.0,
                    step=0.5
                )

                st.markdown("### Task Dependency")

                st.caption(
                    "Select the task that must be completed "
                    "before this new task can start."
                )

                prereq = st.selectbox(
                    "This task depends on:",
                    prereq_options,
                    format_func=prerequisite_label
                )

                ok = st.form_submit_button("Add Task")

            if ok:

                if not title.strip():

                    st.error("Please enter a task title.")

                else:

                    try:

                        add_task(
                            uid,
                            c["id"],
                            title,
                            due,
                            importance,
                            effort,
                            DB,
                            prereq["id"] if prereq else None
                        )

                        st.success(
                            "Task added successfully!"
                        )

                        st.rerun()

                    except Exception as e:

                        st.error(str(e))


        # MANAGE TASKS
        st.divider()

        st.subheader("Manage Tasks")

        all_tasks = [
            dict(t)
            for t in tasks_for(uid, DB)
        ]

        if not all_tasks:

            st.info("No tasks added yet.")

        else:

            task_lookup = {
                t["id"]: t
                for t in all_tasks
            }

            for t in all_tasks:

                with st.expander(
                    f'{t["title"]} — '
                    f'{t["course_code"]} — '
                    f'{t["due_date"]}'
                ):

                    st.write(
                        f'Importance: {t["importance"]}/5'
                    )

                    st.write(
                        f'Effort: {t["effort"]} hours'
                    )

                    st.write(
                        f'Priority Score: {priority_score(t)}'
                    )

                    # SHOW PREREQUISITE
                    prerequisite_id = t["prerequisite_id"]

                    if prerequisite_id:

                        prerequisite = task_lookup.get(
                            prerequisite_id
                        )

                        if prerequisite:

                            st.write(
                                "**Prerequisite Task:** "
                                + prerequisite["title"]
                            )

                            if prerequisite["status"] == "Completed":

                                st.success(
                                    "Prerequisite completed. "
                                    "This task is unlocked."
                                )

                            else:

                                st.warning(
                                    "Complete the prerequisite "
                                    "before starting this task."
                                )

                        else:

                            st.warning(
                                "Prerequisite task not found."
                            )

                    else:

                        st.write(
                            "**Prerequisite:** None"
                        )

                    statuses = [
                        "Pending",
                        "In Progress",
                        "Completed"
                    ]

                    new_status = st.selectbox(
                        "Status",
                        statuses,
                        index=statuses.index(t["status"]),
                        key=f'status{t["id"]}'
                    )

                    a, b = st.columns(2)

                    if a.button(
                        "Update Status",
                        key=f'update{t["id"]}'
                    ):

                        try:

                            update_status(
                                uid,
                                t["id"],
                                new_status,
                                DB
                            )

                            st.success("Status updated.")

                            st.rerun()

                        except Exception as e:

                            st.error(str(e))

                    if b.button(
                        "Delete Task",
                        key=f'del{t["id"]}'
                    ):

                        delete_task(
                            uid,
                            t["id"],
                            DB
                        )

                        st.success("Task deleted.")

                        st.rerun()


    # WORKLOAD AND SCHEDULE
    elif page == "Workload & Schedule":

        st.subheader("Set Daily Study Availability")

        with st.form("availability"):

            day = st.date_input(
                "Day",
                value=date.today()
            )

            hours = st.number_input(
                "Available Study Hours",
                min_value=0.0,
                max_value=24.0,
                value=3.0
            )

            ok = st.form_submit_button("Save Availability")

        if ok:

            from database import connect

            with connect(DB) as con:

                con.execute(
                    """
                    INSERT INTO availability
                    (user_id, day, hours)
                    VALUES (?, ?, ?)
                    ON CONFLICT(user_id, day)
                    DO UPDATE SET hours = excluded.hours
                    """,
                    (uid, day.isoformat(), hours)
                )

            st.success("Availability saved.")

        st.subheader("Generate Suggested Schedule")

        start = st.date_input(
            "Schedule Start Date",
            value=date.today(),
            key="sched_start"
        )

        length = st.slider(
            "Number of Days",
            1,
            14,
            7
        )

        if st.button("Generate Schedule"):

            plan, missed = generate_schedule(
                uid,
                start,
                length,
                DB
            )

            for d, items in plan.items():

                st.markdown(f"**{d}**")

                if items:

                    for title, hrs in items:

                        st.write(
                            f"• {title}: {hrs} hour(s)"
                        )

                else:

                    st.caption(
                        "No task allocated for this day."
                    )

            if missed:

                st.warning(
                    "Not scheduled in this period: "
                    + ", ".join(missed)
                )

        st.subheader("Deadline / Capacity Warnings")

        warnings = conflicts(uid, DB)

        if warnings:

            for w in warnings:

                st.warning(w)

        else:

            st.success("No current conflicts detected.")


    # ANALYTICS
    elif page == "Analytics":

        d = analytics(uid, DB)

        st.subheader("Study Analytics")

        st.metric(
            "Completion Percentage",
            f'{d["completion_pct"]}%'
        )

        st.progress(
            int(d["completion_pct"])
        )

        st.write(
            f'Completed: {d["completed"]} / {d["total"]}'
        )

        st.write(f'Pending: {d["pending"]}')

        st.write(f'Overdue: {d["overdue"]}')

        st.write(
            f'Remaining Workload: '
            f'{d["remaining_hours"]} hours'
        )


# APPLICATION START
token = st.session_state.get("token")

uid = verify_token(token) if token else None

if uid:

    st.session_state.user_id = uid

    main_app(uid)

else:

    st.session_state.pop("user_id", None)

    auth_screen()
