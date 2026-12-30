# Software Design Specification (SDS)

## Project Team
- Adil — 2412201
- Ali Murtaza Siyal — 2412109
- Muhammad Saleh — 2412132

## Smart Academic Workload Planner

### 1. Architecture
Layered architecture:
1. Presentation: `app.py` (Streamlit UI).
2. Authentication: `auth.py` (password hashing and JWT).
3. Business services: `services.py` (priority, workload, dependencies, schedule and analytics).
4. Data access: `database.py` (SQLite connection and schema).

### 2. Module Responsibilities
- `database.py`: create tables, initialize database and insert demonstration data once.
- `auth.py`: register, authenticate, issue JWT and validate JWT.
- `services.py`: enforce course ownership, task rules, priority and scheduling calculations.
- `app.py`: display forms, dashboard and results.
- `tests/`: isolated automated tests.

### 3. Database Design
**users**(id PK, username UNIQUE, password_hash, role)
**courses**(id PK, user_id FK, name, code; unique user_id+code)
**tasks**(id PK, user_id FK, course_id FK, title, due_date, importance, effort, status, prerequisite_id self-FK)
**availability**(id PK, user_id FK, day, hours; unique user_id+day)

All user-owned reads and writes include `user_id` ownership conditions.

### 4. Key Algorithms
Priority score:
`P = (2 × U) + (2 × I) − (0.25 × E)`
where `U = 10 / (days remaining + 1)`, `I = importance (1–5)`, and `E = estimated effort in hours`. Higher scores are displayed first.

Scheduling heuristic:
1. Select incomplete tasks and sort by descending priority.
2. Visit each day in the requested period.
3. Read that user's available hours for the day.
4. Allocate no more than remaining capacity or task effort.
5. Skip tasks with incomplete prerequisites.
6. Report tasks that receive no allocation in the period.

### 5. Authentication and Authorization
Passwords are stored as Werkzeug password hashes. Login issues an HS256 JWT containing `sub`, `role`, `iat` and `exp`. The application validates the token before showing authenticated workflows. Database service functions use the authenticated user ID in ownership filters. The development secret can be overridden using `JWT_SECRET`.

### 6. UML / Design Diagrams
See `diagrams/architecture.mmd`, `diagrams/use_case.mmd`, `diagrams/class.mmd` and `diagrams/login_sequence.mmd`.
