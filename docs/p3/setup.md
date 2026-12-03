# RoomRadar Development Setup

## Implementation and branches

The backend on p3/adam provides database-backed room browsing,
filtering, occupancy lookup and anonymous report submission.

The integration/ui-check branch combines that backend with Tien's
browser interface for integration testing. It is not the final release.

These branch instructions apply while the associated PRs are under
review. After integration into main, use main as the shared baseline.

## Prerequisites

- Git
- Standard Python 3.12
- PostgreSQL 17, including command-line tools
- An editor such as VS Code
- A modern browser

Windows instructions were exercised during development.
Independent clean-clone verification remains assigned to Jeimy.

## Clone the complete repository

Use a local folder outside OneDrive or other synchronized folders.

```powershell
git clone https://github.com/BigKhaz15/RoomRadar.git
cd RoomRadar
git fetch origin
```

For backend development and API testing:

```powershell
git switch p3/adam
```

For the combined browser/backend checkpoint:

```powershell
git switch integration/ui-check
```

For your own contributions, work on your assigned branch.
Do not push changes to another member's branch without coordination.

Before switching branches, run git status and preserve any
uncommitted work. Do not discard changes merely to switch branches.

## Create the Python environment

Run from the repository root:

```powershell
py -3.12 -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements-dev.txt
```

Activation is optional because commands use the environment directly.
Create a separate environment on each computer.

The backend requires psycopg[binary], declared in requirements.txt.
If pytest is not yet included in your branch's requirements-dev.txt,
install it locally:

```powershell
& ".\.venv\Scripts\python.exe" -m pip install pytest
```

Never commit .venv, real .env files or credentials.

## Create development and test databases

Ensure PostgreSQL 17 is running:

```powershell
Get-Service -Name "*postgres*" -ErrorAction SilentlyContinue
```

Open PostgreSQL as the local administrator:

```powershell
& "C:\Program Files\PostgreSQL\17\bin\psql.exe" -U postgres -h localhost -d postgres
```

Adjust the installation path if necessary.

For a fresh installation, run these SQL statements:

```sql
CREATE DATABASE roomradar;
CREATE ROLE roomradar_test_user LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;
CREATE DATABASE roomradar_test OWNER roomradar_test_user;
```

If a database or role already exists, skip its creation statement.
Do not drop existing databases to repeat setup.

Set the test account password by entering this command separately:

```text
\password roomradar_test_user
```

Enter the password twice when prompted. Wait for the PostgreSQL prompt
to return before entering another command.

### Updating an existing test database

If roomradar_test was previously created under postgres, change its
ownership:

```sql
ALTER DATABASE roomradar_test OWNER TO roomradar_test_user;
```

Connect to the test database:

```text
\connect roomradar_test
```

If the rooms and reports tables already exist, update their ownership:

```sql
ALTER TABLE public.rooms OWNER TO roomradar_test_user;
ALTER TABLE public.reports OWNER TO roomradar_test_user;
```

These ownership changes apply only to the disposable test database.

Exit PostgreSQL:

```text
\q
```

The tests require the database name roomradar_test and the role
roomradar_test_user. They clear the test tables before and after tests.
Never use this database for development or demonstration data.

## Configure the terminal session

Run these commands in PowerShell, from the repository root.

Configure the development connection using your local postgres password:

```powershell
$dbCredential = Get-Credential -UserName postgres -Message "Enter your local PostgreSQL administrator password"
$env:PGPASSWORD = $dbCredential.GetNetworkCredential().Password
$env:DATABASE_URL = "postgresql://postgres@localhost:5432/roomradar"
Remove-Variable dbCredential
```

The postgres administrator connection is for local development only.

Configure the separate test connection using the test account password:

```powershell
$testPassword = Read-Host "Test account password" -AsSecureString
$testCredential = [System.Net.NetworkCredential]::new("", $testPassword)
$encodedTestPassword = [uri]::EscapeDataString($testCredential.Password)
$env:TEST_DATABASE_URL = "postgresql://roomradar_test_user:${encodedTestPassword}@localhost:5432/roomradar_test"
$env:PYTHONPATH = "src"
Remove-Variable testPassword, testCredential, encodedTestPassword
```

Verify the test connection without printing its credentials:

```powershell
& ".\.venv\Scripts\python.exe" -c "import os, psycopg; conn = psycopg.connect(os.environ['TEST_DATABASE_URL']); print(conn.execute('SELECT current_database(), current_user').fetchone()); conn.close()"
```

Expected output:

```text
('roomradar_test', 'roomradar_test_user')
```

These environment settings last only for the current terminal session.
Repeat configuration when opening a new terminal. The application does
not automatically load .env files.

Never commit or share passwords or credential-bearing connection strings.

## Initialize the development catalog

```powershell
& ".\.venv\Scripts\python.exe" -m roomradar.database init-and-seed
```

A fresh database should report four inserted rooms.
Repeating the command should insert zero new rooms.

The catalog is synthetic demonstration data, not verified campus data.

## Run the application

```powershell
& ".\.venv\Scripts\python.exe" -m uvicorn roomradar.main:app --app-dir src --reload
```

Open:

- Browser page: http://127.0.0.1:8000/
- Health: http://127.0.0.1:8000/health
- API documentation: http://127.0.0.1:8000/docs
- Room catalog: http://127.0.0.1:8000/api/rooms

The full browser interface requires a branch containing Tien's UI,
such as integration/ui-check. The backend-only branch may still show
the starter page at /.

Expected health response:

```json
{"status":"ok"}
```

Health confirms that the API responds; it does not prove database readiness.

A successful /api/rooms response should contain the seeded catalog.

Stop the server with Ctrl+C.

## Available business endpoints

- GET /api/rooms
- GET /api/rooms/{room_identifier}
- GET /api/rooms/{room_identifier}/occupancy
- POST /api/rooms/{room_identifier}/reports

Example report body:

```json
{"observation":"Occupied"}
```

Submit reports through the API documentation or the integrated UI.
Successful submissions return HTTP 201 after database commit.

Building and amenity filters use exact catalog values.
For example, use Demo Building A, not DEMO-A-101.

See api-contract.md for response fields and behavior.

## Run automated tests

Stop the server if using the same terminal, then run:

```powershell
& ".\.venv\Scripts\python.exe" -m pytest tests/ -v
```

Database tests require TEST_DATABASE_URL and clear tables in that database.
Never point it at development, demonstration or other valuable data.

Do not bypass database safety checks. Different URL strings do not
necessarily identify different databases; confirm the actual database
names and server before running destructive fixtures.

If TEST_DATABASE_URL is absent, repository tests may be skipped.
A run with skipped database tests does not verify PostgreSQL behavior.

Test counts vary as teammates add tests. Record the actual commit,
command, environment, passed/failed/skipped counts and output.

A TestClient/httpx deprecation warning has been observed.
Record warnings separately from failures; do not change dependencies
solely to hide a warning.

Malak maintains broader HTTP integration tests and quality evidence.
Passing the existing suite does not establish every browser or failure case.

## Git identity and reviews

Use your own GitHub account and university email for new commits.

Check locally:

```powershell
git config user.name
git config user.email
```

Add and verify your university email in your GitHub account.

Commit meaningful changes and open a PR linked to your assignment issue.
Another teammate must read and merge your PR. Do not merge your own PR.

Only work merged into main before the deadline counts for submission.
Record your own authored commit IDs and relevant PR numbers.

## Receive merged changes

With your current work committed:

```powershell
git fetch origin
git merge origin/main
& ".\.venv\Scripts\python.exe" -m pip install -r requirements-dev.txt
```

If conflicts occur, inspect them or ask for help.
Do not blindly accept one version or discard teammates' work.

## Troubleshooting

- Connection refused: check the PostgreSQL service, host and port.
- Authentication failure: repeat the password/configuration step.
- Missing DATABASE_URL: configure the current terminal.
- Missing psycopg or another dependency: install requirements-dev.txt
  using the project's .venv Python.
- Empty catalog: initialize and seed the development database.
- Missing business endpoints: check your branch and whether API changes
  are included.
- Missing full UI: use a branch containing Tien's interface.
- Port 8000 already in use: stop the previous application process.

Do not include credentials in screenshots, issues or test logs.

## Independent verification

Jeimy performs the final clean-clone check on a separate machine.
Record actual commands, prerequisite versions, commit, results and failures
under docs/p3/evidence/clean-clone/ for Appendix B.

macOS/Linux setup still requires platform-specific instructions and
independent verification.