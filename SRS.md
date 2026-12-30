# Software Requirements Specification (SRS)

## Project Team
- Adil — 2412201
- Ali Murtaza Siyal — 2412109
- Muhammad Saleh — 2412132

## Smart Academic Workload Planner

### 1. Introduction
**Purpose:** Define requirements for a local multi-user application that helps students plan, prioritize, schedule and monitor academic work.

**Intended audience:** Students, instructor, developers and testers.

**Product scope:** Users maintain courses, tasks, deadlines, estimated effort, importance, dependencies and daily study availability. The system calculates priority, workload, conflicts, schedule suggestions and progress indicators.

### 2. Overall Description
**Product perspective:** A locally executed Python desktop-browser application using Streamlit and SQLite. It is not a cloud or mobile application.

**User class:** Student. Each student has a private account and can access only their own courses, tasks and availability.

**Operating environment:** Python 3.10+, modern desktop browser, Windows or Linux, local SQLite database.

**Constraints:** No cloud deployment, third-party API integration or advanced AI/ML. A documented heuristic is used for scheduling.

### 3. Functional Requirements
- **FR-01 Course/task management:** Create, view, update task status and delete tasks; create and view courses.
- **FR-02 Priority:** Calculate task priority from urgency, importance and estimated effort.
- **FR-03 Workload:** Sum remaining estimated hours and compare with configured daily capacity.
- **FR-04 Conflict detection:** Report overdue tasks, multiple same-day deadlines and capacity overload.
- **FR-05 Schedule:** Allocate tasks by priority into available daily capacity and report unscheduled tasks.
- **FR-06 Dependencies:** A dependent task cannot be completed before its prerequisite.
- **FR-07 Analytics:** Calculate completed, pending, overdue, remaining hours and completion percentage.
- **FR-08 Registration/login:** Validate credentials, prevent duplicate usernames and hash passwords.
- **FR-09 JWT:** Issue signed JWTs with subject, role, issue time and expiry; reject invalid or expired tokens.
- **FR-10 Dashboard:** Provide login, registration and authenticated student workflows.
- **FR-11 Logout:** Clear locally held token and require login again.

### 4. Non-Functional Requirements
Usability: labels and workflows are understandable to students.
Maintainability/modularity: presentation, authentication, business services and persistence are separated.
Reliability: validate input and handle invalid values safely.
Integrity: preserve task ownership and prerequisite rules.
Portability: provide local setup instructions.
Privacy: database queries are scoped by user ID.

### 5. User Stories and Acceptance Criteria
- As a student, I can register and log in; acceptance: valid credentials produce a JWT and invalid credentials fail.
- As a student, I can add a course and task; acceptance: saved records appear only in my account.
- As a student, I can see priority and conflicts; acceptance: values are calculated from saved data.
- As a student, I can set daily capacity; acceptance: generated allocations never exceed capacity.
- As a student, I can complete tasks; acceptance: prerequisites must be completed first.

### 6. Assumptions and Risks
Users enter realistic effort and availability. The local database file must be protected by the operating-system account. Schedule suggestions are planning aids, not guaranteed academic advice.
