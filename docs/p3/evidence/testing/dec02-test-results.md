# RoomRadar P3 – December 2 Integration Testing Results

**Owner:** Malak Zaarour
**Date:** December 2, 2026
**Branch:** p3/malak
**Implementation commit:** a67c44ba4d3c39531097a90041014032bb1354d6

## 1. Objective

Execute the combined regression and integration test suite,
verify actual PostgreSQL behavior, establish safe database
isolation, and measure application quality.

## 2. Testing Environment

- Windows
- Python 3.12.10
- pytest 9.2.0
- pytest-cov 7.1.0
- coverage 7.17.5
- PostgreSQL 17.12
- psycopg 3.3.9
- Dedicated local database: roomradar_test
- Dedicated database role: roomradar_test_user

Database credentials are excluded from the repository
and testing evidence.

## 3. Shared Database Fixtures

Shared fixtures were implemented in tests/conftest.py:

- test_database_url
- pg_conn
- seeded_pg_conn

Supporting safety functions:

- verify_test_database
- get_database_identity
- reset_test_database

Roshan's repository tests were refactored to reuse the
shared fixtures while preserving their original scenarios
and assertions.

## 4. Database Safety Verification

| Safety scenario | Expected result | Actual result |
|---|---|---|
| Identical development and test URLs | Abort before database modification | PASS |
| Different URLs targeting the same database | Safety abort | PASS |
| Incorrect database name | Safety abort | PASS |
| Valid isolated database | Connection permitted | PASS |
| Cleanup after successful tests | Zero remaining rooms and reports | PASS |
| Cleanup after failed tests | Zero remaining rooms and reports | PASS |

A temporary test intentionally raised an AssertionError
after creating synthetic records. Subsequent database
queries confirmed zero remaining rooms and zero remaining
reports.

The temporary failing test was removed from the permanent
regression suite.

The safety checks reduce the risk of accidental modification
of development data. They still require a dedicated,
disposable test database and do not guarantee isolation
under every possible network configuration.

## 5. Defect Identification and Resolution

### DEF-01: Incorrect Latest-Report Selection

Oracle: FR-12, ADR-02 and API contract section 7.

A deterministic integration test submitted two reports
where the second accepted report had an earlier timestamp.

Expected acceptance order: 2
Actual acceptance order: 1

Initial test result:

AssertionError: assert 1 == 2

Root cause:

The repository prioritized submission_time before
acceptance_order when selecting the latest report.

Correction:

The query was changed to ORDER BY acceptance_order DESC.

The report timestamp assignment was also changed from NOW()
to clock_timestamp() to better align with the requirement
that timestamps be assigned after obtaining the room lock.

The acceptance-order regression test passed following
the correction.

The timestamp change has not been independently verified
with a targeted lock-timing test.

Status: Acceptance-order defect corrected and regression
verified.

No separate GitHub defect issue was created. The defect,
reproduction scenario, correction and result are documented
in this evidence file.

## 6. Combined Test Execution

Command:

python -m pytest tests/ -v --cov=roomradar --cov-branch --cov-report=term-missing --tb=short

| Test file | Executed | Passed |
|---|---:|---:|
| test_api.py | 4 | 4 |
| test_error_handlers.py | 4 | 4 |
| test_status.py | 6 | 6 |
| test_catalog.py | 9 | 9 |
| test_repository.py | 6 | 6 |
| test_integration.py | 7 | 7 |
| Total | 36 | 36 |

| Measurement | Result |
|---|---:|
| Tests collected | 36 |
| Tests passed | 36 |
| Tests failed | 0 |
| Tests skipped | 0 |
| Subtests passed | 16 |
| Warnings | 1 |
| Execution time | 4.97 seconds |

Raw evidence: dec02-test-output.txt

The implementation commit was created after the successful
test execution to capture the tested source changes.

## 7. Coverage Measurements

| Measurement | Covered | Total | Coverage |
|---|---:|---:|---:|
| Statements | 208 | 265 | 78.49% |
| Branches | 25 | 38 | 65.79% |
| Combined | 233 | 303 | 76.90% |

Rounded combined coverage: 77%.

### Module Coverage

| Module | Reported combined coverage |
|---|---:|
| catalog.py | 86% |
| config.py | 0% |
| database.py | 44% |
| error_handlers.py | 100% |
| errors.py | 100% |
| main.py | 100% |
| repository.py | 78% |
| schemas.py | 100% |
| status.py | 100% |

### Coverage Progression

| Date | Passing tests | Statement coverage | Branch coverage | Rounded combined coverage |
|---|---:|---:|---:|---:|
| November 29 | 14 | 94.6% | 66.7% | 93% |
| December 1 | 23 | 92.8% | 78.6% | 92% |
| December 2 | 36 | 78.49% | 65.79% | 77% |

The coverage percentage decreased following the integration
of substantial PostgreSQL production code. However, covered
statements increased from 129 to 208.

## 8. Integration Behaviors Verified

- Repeatable PostgreSQL initialization and seeding.
- Report persistence and field retention.
- Concurrent report submissions.
- Transaction rollback and previous-report preservation.
- Unknown-room rejection at the repository level.
- Latest-report selection by acceptance order.
- Database-backed catalog retrieval.
- Combined catalog filtering.
- Empty catalog results.
- Existing and nonexistent room lookups.
- Missing-report status.
- Expiration boundaries at 3599, 3600 and 3601 seconds.

## 9. Known Limitations

- Business HTTP endpoints were unavailable during this run.
- Repository and component integration does not establish
  complete HTTP-level integration.
- Default database connection paths remain partially uncovered.
- Database configuration and command-line initialization
  paths remain partially or completely uncovered.
- Timestamp assignment under lock contention has not been
  independently verified.
- Python coverage excludes browser JavaScript.
- Mutation testing was not performed.
- One existing StarletteDeprecationWarning remains.

## 10. Conclusion

All 36 tests passed following the acceptance-order correction.

The test suite provides actual PostgreSQL integration,
component regression, database safety and expiration-boundary
evidence for the available application implementation.

Additional HTTP-level and browser verification is required
when the remaining application components become available.
