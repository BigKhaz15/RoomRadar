# RoomRadar P3 – Combined HTTP Integration and Regression Results

**Author:** Malak Zaarour
**Date:** December 2, 2026
**Branch:** p3/malak
**Commit tested:** f5b9726876b72e15826e132102d99567fb555093
**Related issue:** #27
**Pull request:** #32

## 1. Objective

Complete business HTTP integration testing following the
integration of the API and reporting service into the
application.

Verify the actual FastAPI endpoints against isolated
PostgreSQL storage and rerun the combined regression suite.

## 2. Environment

- Windows
- Python 3.12.10
- pytest 9.2.0
- pytest-cov 7.1.0
- coverage 7.17.5
- PostgreSQL 17.12
- psycopg 3.3.9
- Dedicated isolated PostgreSQL test database

## 3. Implementation Changes

- Resolved the merge conflict in tests/test_repository.py.
- Preserved shared PostgreSQL safety fixtures.
- Preserved the original repository tests.
- Integrated additional repository tests T07 and T08.
- Added the shared db_client fixture.
- Implemented tests/test_api_integration.py.
- Preserved the acceptance-order correction.

The HTTP integration tests use the real FastAPI application
and PostgreSQL storage. Controlled clocks and injected
storage failures are used for deterministic verification
of expiration and rollback behavior.

## 4. HTTP Integration Results

| Test ID | Scenario | Executed cases | Result |
|---|---|---:|---|
| INT-01 | Retrieve all catalog rooms | 1 | PASS |
| INT-02 | Building filtering | 1 | PASS |
| INT-03 | Combined AND filters | 1 | PASS |
| INT-04 | No matching rooms | 1 | PASS |
| INT-05 | Valid Empty and Occupied submissions | 2 | PASS |
| INT-06 | Nonexistent room submission | 1 | PASS |
| INT-07 | Invalid, empty and missing observations | 3 | PASS |
| INT-08 | Storage failure and rollback | 1 | PASS |
| INT-09 | Current occupancy and timestamps | 1 | PASS |
| INT-10 | Missing report | 1 | PASS |
| INT-11 | Expiration at 3599 seconds | 1 | PASS |
| INT-12 | Expiration at 3600 seconds | 1 | PASS |
| INT-13 | Expiration at 3601 seconds | 1 | PASS |
| INT-14 | Anonymous reporting and identity rejection | 1 | PASS |
| INT-15 | Latest accepted report | 1 | PASS |
| INT-16 | Existing room details | 1 | PASS |
| INT-17 | Nonexistent room details and occupancy | 2 | PASS |
| INT-18 | Deferred optional filters | 0 | N/A |
| INT-19 | Capacity boundaries and invalid inputs | 7 | PASS |
| INT-20 | Matching and unknown amenities | 2 | PASS |
| Total | | 30 | PASS |

INT-18 is not applicable because all three specified
catalog filters are implemented.

All 30 HTTP integration cases passed in the initial
execution in 11.93 seconds.

## 5. Combined Regression Results

Command:

python -m pytest tests/ -v --cov=roomradar --cov-branch --cov-report=term-missing --tb=short

| Test file | Executed | Passed |
|---|---:|---:|
| test_api.py | 4 | 4 |
| test_error_handlers.py | 4 | 4 |
| test_status.py | 6 | 6 |
| test_catalog.py | 9 | 9 |
| test_repository.py | 8 | 8 |
| test_integration.py | 7 | 7 |
| test_api_integration.py | 30 | 30 |
| Total | 68 | 68 |

- Tests failed: 0
- Tests skipped: 0
- Subtests passed: 16
- Warnings: 1
- Execution time: 20.10 seconds
- Exit code: 0

## 6. Coverage Measurements

| Measurement | Covered | Total | Percentage |
|---|---:|---:|---:|
| Statements | 282 | 341 | 82.70% |
| Branches | 34 | 48 | 70.83% |
| Combined | 316 | 389 | 81.23% |

Rounded combined coverage: 81%.

### Module Coverage

| Module | Reported combined coverage |
|---|---:|
| api.py | 95% |
| catalog.py | 86% |
| config.py | 0% |
| database.py | 57% |
| error_handlers.py | 100% |
| errors.py | 100% |
| main.py | 100% |
| reporting.py | 69% |
| repository.py | 78% |
| schemas.py | 100% |
| status.py | 100% |

## 7. Oracle Strength

The suite contains 56 test functions producing 68
collected automated test cases through parametrization.

Manual inspection identified:

- Tests without meaningful assertions: 0.
- Tests checking only that nothing threw: 0.
- Tests checking only an expected exception: 1 (T06).
- Mutation testing: Not performed.

T06 verifies the specified RoomNotFoundError exception.
T05 verifies an expected storage exception and additionally
asserts rollback and preservation of the previous report.

The coverage measurements establish how much Python code
was exercised, while the assertion inspection establishes
that tests check expected behavior. Neither establishes
the absence of defects or the ability to detect every
possible implementation error.

## 8. Defects and Regression Verification

The previously identified acceptance-order defect DEF-01
remains corrected. DBI-01, T08 and INT-15 passed.

T07 also verifies that an accepted report is visible
through a separate database connection before the
writer connection closes.

No additional failures were observed in this execution.

## 9. Known Limitations

- Browser JavaScript and live browser expiration are
  not measured by this Python test suite.
- Browser suspension and resume behavior requires
  separate verification.
- Timestamp assignment under lock contention has not
  been independently verified with a targeted timing test.
- Some configuration, database initialization and
  alternative service connection paths remain uncovered.
- Sustained workload and performance testing were not
  performed.
- Mutation testing was not performed.
- One existing StarletteDeprecationWarning remains.
- No flaky behavior was observed in the recorded runs,
  but repeated stress testing was not performed.

## 10. Evidence

- dec02-final-test-output.txt
- dec02-final-coverage-totals.json
- test-inventory.md
- partitions-and-boundaries.md
- tests/README.md

## 11. Conclusion

All 68 automated test cases passed, including all 30
business HTTP integration cases.

All 19 applicable planned HTTP integration scenarios
were exercised successfully. INT-18 was not applicable.

The results establish successful regression testing of
the implemented backend workflows against isolated
PostgreSQL storage at the tested commit.

They do not establish complete browser verification
or the absence of all defects.