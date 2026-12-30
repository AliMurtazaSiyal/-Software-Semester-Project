# Software Test Specification (STS)

## Project Team
- Adil — 2412201
- Ali Murtaza Siyal — 2412109
- Muhammad Saleh — 2412132

## Smart Academic Workload Planner

### 1. Test Strategy
Unit tests verify business and authentication functions. Integration-style tests use an isolated temporary SQLite database. The demonstration database is never used by tests.

### 2. Test Environment
Python 3.10+, pytest, temporary SQLite database, test-only JWT secret.

### 3. Test Cases
| ID | Test | Expected result |
|---|---|---|
| TC-01 | Register valid user | User saved with hashed password |
| TC-02 | Duplicate username | Registration rejected |
| TC-03 | Correct login | Signed JWT returned |
| TC-04 | Incorrect login | Login rejected |
| TC-05 | Invalid token | Token rejected |
| TC-06 | Add task to own course | Task saved |
| TC-07 | Add task to another user's course | Rejected |
| TC-08 | Complete dependent task before prerequisite | Rejected |
| TC-09 | Complete prerequisite then dependent task | Allowed |
| TC-10 | Workload exceeds availability | Overload is true |
| TC-11 | Priority calculation | Positive calculated score |
| TC-12 | Analytics | Counts and percentage reflect stored tasks |

### 4. Execution
Run `pytest -q`. Automated CI runs the same tests on every push and pull request. Tests create their own database under pytest's temporary directory.

### 5. Requirements Traceability
FR-01: TC-06, TC-07
FR-02: TC-11
FR-03: TC-10
FR-04: manual UI verification of warnings
FR-05: manual schedule capacity verification
FR-06: TC-08, TC-09
FR-07: TC-12
FR-08/09: TC-01 through TC-05
FR-10/11: manual Streamlit UI verification
