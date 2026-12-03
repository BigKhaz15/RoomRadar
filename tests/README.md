# RoomRadar Tests

This folder contains tests for the P3 application.

Feature owners write tests for their own behavior. The testing lead
coordinates integration tests, shared fixtures and quality measurements.

Each test must have:
- A clear purpose
- An expected result derived from a requirement, design decision or use-case step
- Assertions that check the expected behavior

Priority risks include:
- Missing reports and the 60-minute expiration boundary
- Latest-report selection and acceptance ordering
- Storage failures and rollback
- Invalid room identifiers and occupancy observations
- Combined filters and no matching rooms

Record actual results, including failures and known gaps.
Do not report the P2 spike results as proof that the P3 application passes.


## Pytest and Coverage

The initial pytest setup preserves the existing unittest error-handler tests and supports the new API tests through shared fixtures.

### Testing Dependencies

The shared testing dependencies are included in requirements-dev.txt
following coordination with Adam on November 29, 2026.

Verified versions:

- Python: 3.12.10
- pytest: 9.2.0
- pytest-cov: 7.1.0
- coverage: 7.17.5

Install the development and testing dependencies from the repository
root using the project's virtual environment:

```powershell
python -m pip install -r requirements-dev.txt
```

Verify dependency compatibility:

```powershell
python -m pip check
```

The dependency configuration was verified on November 29, 2026.
No broken requirements were reported, and all 14 available tests
passed, including eight subtests.

The existing unittest tests remain compatible with pytest.

#### Known TestClient Dependency Warning

The current httpx dependency produces a
StarletteDeprecationWarning recommending httpx2.

The existing dependency is intentionally retained for
this checkpoint to preserve the tested configuration
and avoid introducing an unverified dependency migration
during final integration.

The warning remains visible in the testing evidence.
All 68 automated tests and 16 subtests passed on December 2, 2026, despite the warning.

Migration to the recommended TestClient dependency should
be coordinated with the team and followed by a complete
regression run.

The warning does not establish compatibility with future
Starlette versions.

### Run All Tests

From the repository root, using the project's virtual environment:

```powershell
$env:PYTHONPATH = "src"
python -m pytest tests/ -v
```

### Run API Tests Only

Foundation API tests:

```powershell
python -m pytest tests/test_api.py -v
```

Business HTTP integration tests:

```powershell
python -m pytest tests/test_api_integration.py -v --tb=short
```

The business HTTP integration tests exercise the actual
FastAPI endpoints against isolated PostgreSQL storage.

### Measure Statement and Branch Coverage

```powershell
python -m pytest tests/ -v --cov=roomradar --cov-branch --cov-report=term-missing
```

Coverage is measured for the Python package under src/roomradar/. Browser JavaScript is not included.

### List Collected Tests

```powershell
python -m pytest tests/ --collect-only -q
```

### Shared Fixtures

The client fixture in tests/conftest.py provides a FastAPI TestClient for the actual RoomRadar application and closes the client after each test.

### Database Safety and PostgreSQL Integration

The PostgreSQL integration tests require a dedicated,
disposable test database containing synthetic data only.

Verified local environment:

- PostgreSQL 17.12
- psycopg 3.3.9
- Database: roomradar_test
- Database role: roomradar_test_user

Create the test database with the dedicated test role
as its owner. The role must not have superuser,
database creation, or role creation privileges.

Never use development, demonstration, or production
data for integration testing.

Configure TEST_DATABASE_URL in the terminal session.
Do not store credentials in tracked files or Git commits.

Example PowerShell configuration:

```powershell
$password = Read-Host "Test database password" -AsSecureString
$plainPassword = [System.Net.NetworkCredential]::new("", $password).Password
$encodedPassword = [uri]::EscapeDataString($plainPassword)
$env:TEST_DATABASE_URL = "postgresql://roomradar_test_user:${encodedPassword}@localhost:5432/roomradar_test"
Remove-Variable password, plainPassword, encodedPassword
```

Verify the connection identity:

```powershell
python -c "import os, psycopg; conn = psycopg.connect(os.environ['TEST_DATABASE_URL']); print(conn.execute('SELECT current_database(), current_user').fetchone()); conn.close()"
```

Expected result:

```text
('roomradar_test', 'roomradar_test_user')
```

### Shared PostgreSQL Fixtures

The following shared fixtures are defined in
tests/conftest.py:

- test_database_url: Validates the database configuration.
- pg_conn: Initializes and resets the isolated database.
- seeded_pg_conn: Provides the seeded synthetic catalog.
- db_client: Provides a FastAPI TestClient backed by the
  validated isolated PostgreSQL test database.

Repository and business HTTP integration tests reuse these shared fixtures.

The db_client fixture temporarily sets DATABASE_URL to the validated TEST_DATABASE_URL. The monkeypatch fixture automatically restores the environment afterward.

Safety checks reject identical development and test
URLs, matching detected database identities, incorrect
database names, and incorrect database roles.

Test records are cleared before and after each test.
Cleanup was independently verified following both
successful and intentionally failed tests.

If TEST_DATABASE_URL is absent, database-dependent
tests are skipped.

These mechanisms reduce accidental data modification
risk but require a dedicated disposable test database.

### Run PostgreSQL Integration Tests

```powershell
$env:PYTHONPATH = "src"
python -m pytest tests/test_repository.py tests/test_integration.py -v
```

### Run the Combined Suite With Coverage

```powershell
python -m pytest tests/ -v --cov=roomradar --cov-branch --cov-report=term-missing
```

### Latest Verified Results

December 2, 2026

Tested commit: `f5b9726876b72e15826e132102d99567fb555093`

| Measurement | Result |
|---|---:|
| Automated tests collected | 68 |
| Automated tests passed | 68 |
| Business HTTP integration tests passed | 30/30 |
| Failed tests | 0 |
| Skipped tests | 0 |
| Subtests passed | 16 |
| Warnings | 1 |
| Statement coverage | 82.70% (282/341) |
| Branch coverage | 70.83% (34/48) |
| Combined coverage | 81.23% |
| Execution time | 20.10 seconds |
| Exit code | 0 |

All four business HTTP endpoints were exercised using
the actual FastAPI application and isolated PostgreSQL
storage.

The tests verify catalog filtering, room details,
occupancy status, anonymous reporting, expiration
boundaries, acceptance ordering, validation and
storage failure handling.

Browser JavaScript is not included in these coverage
measurements. Mutation testing, sustained workload
testing and targeted timestamp verification under
lock contention were not performed.

Passing tests and coverage measurements do not
establish the complete absence of defects.

### Testing Evidence

Test inventories, risk analysis, coverage measurements,
and execution results are maintained under:

`docs/p3/evidence/testing/`

Latest evidence files:

- `dec02-final-test-results.md`
- `dec02-final-test-output.txt`
- `dec02-final-coverage-totals.json`
- `test-inventory.md`
- `partitions-and-boundaries.md`

Earlier checkpoint evidence is retained to document
testing progression and defect resolution.

Preliminary foundation test results must not be
interpreted as verification of the complete application.