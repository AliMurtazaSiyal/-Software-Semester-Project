# Smart Academic Workload Planner

## Project Team
- Adil — 2412201
- Ali Murtaza Siyal — 2412109
- Muhammad Saleh — 2412132


A local, multi-user academic workload planner built with Python, Streamlit and SQLite.

## Features
- User registration, login, JWT session token and logout
- User-owned courses and academic tasks (CRUD)
- Priority scoring using urgency, importance and estimated effort
- Daily/weekly workload analysis and overload warnings
- Deadline/conflict detection
- Capacity-aware suggested study schedule
- Task prerequisites and completion validation
- Progress analytics
- Seed demonstration data: two demo users, six courses each, eight tasks per course
- Pytest unit/integration tests and GitHub Actions CI

## Setup (Windows / Ubuntu)
1. Install Python 3.10 or newer.
2. Extract the ZIP and open a terminal in this folder.
3. Create a virtual environment:
   - Windows: `py -m venv .venv` then `.venv\\Scripts\\activate`
   - Ubuntu: `python3 -m venv .venv` then `source .venv/bin/activate`
4. Install packages: `pip install -r requirements.txt`
5. Start the application: `streamlit run app.py`
6. Open the local URL shown by Streamlit (usually http://localhost:8501).

## Demo accounts
- `demo1` / `Demo123!`
- `demo2` / `Demo123!`

Change demo passwords for any real use. The database is created automatically at `data/planner.db`.
The seed data is inserted only when the database is first initialized.

## Tests
Run: `pytest -q`

Tests use a separate temporary SQLite database and do not modify the demo database.

## GitHub / CI
Create a GitHub repository, commit the project, and push it. GitHub Actions runs the test suite on pushes and pull requests. The CI JWT secret is test-only and is configured in the workflow.

## Project documents
- `docs/SRS.md` — Software Requirements Specification
- `docs/SDS.md` — Software Design Specification
- `docs/STS.md` — Software Test Specification
- `docs/diagrams/` — Mermaid UML / architecture diagrams
