# RoomRadar P3 – Test Inventory and Oracle Sources

**Author:** Malak Zaarour  
**Date:** November 25, 2026  
**Last updated:** December 2, 2026
**Status:** Available component and PostgreSQL integration testing completed; business HTTP integration pending.

## 1. Test Design

Each integration test has a stable identifier, a defined scenario, an explicit expected result, and a specification-based oracle. Expected results are derived from the P2 requirements and proposed P3 API contract, independently of application output.

Controlled synthetic room records and report timestamps will be used to ensure repeatable results.

## 2. Planned API Integration Tests

| Test ID | Test scenario | Expected result | Oracle source | Status |
|---|---|---|---|---|
| INT-01 | Retrieve all catalog rooms | 200; all seeded rooms returned in room_identifier order, including Unknown rooms | FR-06; Contract §§1, 3 | Planned |
| INT-02 | Filter rooms by building | 200; only rooms in the selected building returned | FR-04; Contract §3 | Planned |
| INT-03 | Apply combined implemented filters | 200; every returned room satisfies all supplied filters | FR-09; Contract §3 | Planned |
| INT-04 | Apply filters with no matches | 200; empty rooms array | Contract §3 | Planned |
| INT-05 | Submit valid anonymous Empty and Occupied reports | 201 after successful storage; correct acknowledgment and accepted report fields | FR-02, FR-11, FR-15; Contract §3 | Planned |
| INT-06 | Submit a report for a nonexistent room | 404 ROOM_NOT_FOUND; no report stored | Contract §§3–4 | Planned |
| INT-07 | Submit invalid or missing observations | 422 VALIDATION_ERROR; no report stored | Contract §§3–4 | Planned |
| INT-08 | Simulate known storage failure | 503 STORAGE_UNAVAILABLE; no success acknowledgment; previous accepted report preserved | FR-11, FR-15; Contract §§3–4 | Planned |
| INT-09 | Retrieve occupancy for a current report | 200; correct status label, UTC report timestamp, expiration time and remaining seconds | FR-01, FR-05, FR-13; Contract §§2, 7 | Planned |
| INT-10 | Retrieve occupancy without an existing report | 200; Unknown, null timestamps and zero remaining seconds | FR-01; Contract §2 | Planned |
| INT-11 | Retrieve occupancy at report age 3599 seconds | Reported status; one second remaining with controlled time | FR-01; ADR-03; Contract §7 | Planned |
| INT-12 | Retrieve occupancy at report age 3600 seconds | Unknown; retained timestamps and zero remaining seconds | FR-01, FR-14; ADR-03; Contract §7 | Planned |
| INT-13 | Retrieve occupancy at report age 3601 seconds | Unknown; retained timestamps and zero remaining seconds | FR-01, FR-13; ADR-03; Contract §7 | Planned |
| INT-14 | Verify anonymous reporting and reject extra identity fields | Valid anonymous requests accepted; additional fields rejected with 422; identifying information not echoed | FR-02; Contract §§1, 3–4 | Planned |
| INT-15 | Submit multiple valid reports for the same room | Occupancy reflects the report with the latest acceptance order | FR-12; ADR-02; Contract §7 | Planned |
| INT-16 | Retrieve a specific existing room | 200; correct identifier, building, capacity, amenities and occupancy fields | FR-03; Contract §§2–3 | Planned |
| INT-17 | Retrieve details or occupancy for a nonexistent room | 404 ROOM_NOT_FOUND | Contract §§3–4 | Planned |
| INT-18 | Supply a deferred optional filter, if applicable | 422; unsupported filter is not silently ignored | Contract §3 | Conditional |
| INT-19 | Verify minimum-capacity boundaries, if implemented | Only rooms meeting or exceeding the threshold are returned; invalid thresholds rejected | FR-07; Contract §3 | Conditional |
| INT-20 | Verify amenity filtering, if implemented | Only matching rooms returned; unknown amenities produce an empty result | FR-08; Contract §3 | Conditional |

## 3. Assertion Strategy

Tests will verify more than HTTP response codes. Where applicable, assertions will examine:

- Exact room identifiers and expected catalog records.
- Response body fields and error codes.
- Stored report contents and acceptance ordering.
- Preservation of previously accepted reports after failed submissions.
- Status labels, report timestamps and expiration boundaries.
- Absence of identifying fields in reporting responses.
- Consistency between server time and occupancy calculations.

Expected values will be defined using controlled fixtures and specification requirements, not copied from application responses.

## 4. Coordination with Feature Owners

| Owner | Testing responsibility |
|---|---|
| Adam | Reporting component tests, API implementation and shared error handling |
| Roshan | Actual PostgreSQL transactions, concurrency, rollback and repository tests |
| Raghameena | Catalog filtering and status calculation component tests |
| Tien and Jeimy | Browser behavior, live expiration and end-to-end verification |
| Malak | Shared fixtures, API integration tests, combined suite execution and quality measurements |

Feature owners' test IDs and results will be incorporated into the final combined test inventory once their tests are available.

## 5. Current Status and Limitations

The business API integration tests listed in Section 2
remain planned or conditional. Implemented foundation
and component tests are documented in subsequent sections.

The four existing starter error-handler tests passed on November 25, 2026, as recorded in starter-test-results.md. Those tests provide preliminary evidence only and do not verify the complete application.

Any mocked dependencies will be identified in the corresponding test evidence. Mocked storage behavior will not be presented as proof of actual PostgreSQL transaction correctness.

The proposed API contract and optional filter scope must be confirmed before finalizing test implementation. Untested partitions and boundaries will remain marked NONE until corresponding tests exist.

## 6. Implemented Foundation API Tests

The following tests were implemented on November 26, 2026, using the shared TestClient fixture in tests/conftest.py and the actual RoomRadar FastAPI application.

| Test ID | Test function | Expected result | Oracle source | Status |
|---|---|---|---|---|
| API-001 | test_api_001_health_endpoint | HTTP 200 and exact JSON response containing status: ok | API contract §3 | PASS |
| API-002 | test_api_002_homepage | HTTP 200, HTML content type and RoomRadar text | P3 team guide, page 3 | PASS |
| API-003 | test_api_003_openapi_schema | HTTP 200, RoomRadar application title and registered GET /health endpoint | P3 team guide, page 3; API contract §3 | PASS |

**Implementation files:**

- tests/conftest.py
- tests/test_api.py

**Supporting evidence:**

- docs/p3/evidence/testing/foundation-test-results.md

The three tests passed individually and as part of the combined seven-test suite.

These tests establish basic application availability and route registration. They do not verify database readiness, catalog filtering, report persistence or occupancy expiration.

The planned INT-01 through INT-20 integration tests remain pending until the required application components and isolated database fixtures are available.

## 7. Database Environment Safety Test

**Date:** November 28, 2026

| Test ID | Test function | Expected result | Oracle source | Status |
|---|---|---|---|---|
| API-004 | test_api_004_database_environment_safety | The foundation client removes the inherited DATABASE_URL environment variable, and the health endpoint continues to return HTTP 200 with the expected response body. | Issue #27 – Database safety requirement | PASS |

### Additional Fixture Development

The following reusable fixtures were added to tests/conftest.py:

- sample_rooms: Three controlled synthetic room records.
- fixed_now: A deterministic UTC timestamp for expiration testing.
- sample_report: A synthetic accepted occupancy report.
- Updated client: Temporarily removes DATABASE_URL during foundation API testing.

### Actual Regression Results

Command: `python -m pytest tests/ -v`

- Tests collected: 8
- Tests passed: 8
- Tests failed: 0
- Tests skipped: 0
- Subtests passed: 4
- Warnings: 1
- Execution time: 0.20 seconds

### Limitations

API-004 verifies the removal of an inherited database environment variable during foundation testing. It does not establish PostgreSQL database isolation, environment restoration, transaction correctness, or safe database cleanup.

The synthetic room and report fixtures have not yet been exercised by business API integration tests.

Actual database integration remains dependent on Roshan's implementation and the agreed isolated test database configuration.

## 8. Integrated Status Component Tests

**Date:** November 29, 2026
**Test author:** Raghameena Ramasubbu
**Reviewer:** Malak Zaarour
**Pull request:** #33
**Source:** tests/test_status.py

The following component tests were independently reviewed and
executed before being merged into main.

The IDs below are inventory reference IDs assigned for
reporting and traceability purposes.

| Test ID | Test function | Expected result | Oracle | Result |
|---|---|---|---|---|
| STAT-01 | test_missing_report_is_unknown | Unknown, null timestamps, zero remaining seconds | Contract §2 | PASS |
| STAT-02 | test_active_report_shows_observation_label | Correct Empty and Occupied labels and timing | Contract §§2, 7 | PASS |
| STAT-03 | test_fresh_report_has_full_lifetime | 3600 remaining seconds | Contract §7 | PASS |
| STAT-04 | test_one_second_before_expiry_is_still_active | Reported Empty with one second remaining | Contract §7 | PASS |
| STAT-05 | test_remaining_seconds_are_not_rounded | 30.5 remaining seconds | Contract §2 | PASS |
| STAT-06 | test_expired_report_is_unknown_and_keeps_timestamps | Unknown, retained timestamps and zero remaining seconds | Contract §§2, 7 | PASS |

## 9. Updated Combined Suite

| Test owner | Executed | Passed |
|---|---:|---:|
| Adam | 4 | 4 |
| Malak | 4 | 4 |
| Raghameena | 6 | 6 |
| Total | 14 | 14 |

Commit tested: 25c47375e0c87a0f0ac10ae43ff486c85b44a7a6

Supporting evidence:

- nov29-test-results.md
- nov29-test-output.txt
- meena-status-review.md
- meena-status-review-output.txt

The exact 3601-second expiration boundary remains untested.

The STAT tests verify component-level status calculation.
They do not establish API integration, database persistence,
or browser expiration behavior.

The planned INT-01 through INT-20 business API integration
tests remain pending.

## 10. Integrated Catalog Component Tests

**Date:** December 1, 2026  
**Test author:** Raghameena Ramasubbu  
**Reviewer:** Malak Zaarour  
**Pull request:** #35  
**Source:** tests/test_catalog.py

The following catalog component tests were independently
reviewed and executed before being merged into main.

| Test ID | Test function | Expected result | Oracle | Result |
|---|---|---|---|---|
| C01 | test_c01_no_filters_returns_every_room | All rooms returned in identifier order | Contract §3 | PASS |
| C02 | test_c02_results_ordered_by_room_identifier | Results sorted by room_identifier | Contract §3 | PASS |
| C03 | test_c03_building_returns_all_and_only_that_building | Only rooms in the requested building | Contract §3 | PASS |
| C04 | test_c04_minimum_capacity_includes_boundary_and_above | Rooms meeting or exceeding the capacity threshold | Contract §3 | PASS |
| C05 | test_c05_amenity_excludes_rooms_without_it | Only rooms containing the requested amenity | Contract §3 | PASS |
| C06 | test_c06_combined_filters_use_and | All supplied filters satisfied using AND logic | Contract §3 | PASS |
| C07 | test_c07_no_matches_returns_empty_list | Empty list when no rooms match | Contract §3 | PASS |
| C08 | test_c08_known_room_returns_its_record | Correct room record returned | Contract §6 | PASS |
| C09 | test_c09_unknown_room_returns_none | None returned | Contract §6 | PASS |

The catalog tests use an in-memory FakeRepository.
Actual PostgreSQL queries and HTTP-level integration
remain unverified.

## 11. Updated Combined Suite – December 1

| Test owner | Executed | Passed |
|---|---:|---:|
| Adam | 4 | 4 |
| Malak | 4 | 4 |
| Raghameena – Status | 6 | 6 |
| Raghameena – Catalog | 9 | 9 |
| Total | 23 | 23 |

Commit tested: bad0d173c087e60874b45a65425eeeaeadb451d9

- Tests failed: 0
- Tests skipped: 0
- Subtests passed: 16
- Warnings: 1
- Execution time: 0.53 seconds
- Exit code: 0
- Statement coverage: 92.8%
- Branch coverage: 78.6%
- Rounded combined coverage: 92%

Supporting evidence:

- dec01-test-results.md
- dec01-test-output.txt
- meena-catalog-review.md
- meena-catalog-review-output.txt

### Remaining Limitations

- Actual PostgreSQL integration remains unverified.
- Isolated database fixtures and safe cleanup remain pending.
- Exact 3601-second expiration boundary remains untested.
- Business API integration tests INT-01 through INT-20
  remain pending or conditional.
- Browser behavior requires separate verification.

The component tests provide preliminary evidence for
the planned integration scenarios but do not establish
complete application integration.

## 12. PostgreSQL Repository Integration Tests

**Date:** December 2, 2026
**Test author:** Roshan
**Integration testing and shared fixtures:** Malak Zaarour
**Source:** tests/test_repository.py
**Related pull request:** #34

| Test ID | Scenario | Oracle | Result |
|---|---|---|---|
| T01 | Repeatable initialization and seeding | ADR-02; Issue #24 | PASS |
| T02 | Report persistence and timestamp retention | FR-11; ADR-02 | PASS |
| T03 | Equal-timestamp acceptance ordering | FR-12; ADR-02 | PASS |
| T04 | Eight concurrent report submissions | FR-12; ADR-02 | PASS |
| T05 | Transaction rollback and prior-report preservation | FR-15; ADR-02 | PASS |
| T06 | Nonexistent room rejection | FR-15 | PASS |

All six repository tests passed against an actual isolated
PostgreSQL database using the shared fixtures.

## 13. Database-Backed Integration Tests

**Author:** Malak Zaarour
**Source:** tests/test_integration.py

The following inventory reference IDs identify the seven
database-backed integration tests.

| Reference ID | Scenario | Related planned API test | Result |
|---|---|---|---|
| DBI-01 | Latest report selected by acceptance order | INT-15 | PASS after fix |
| DBI-02 | Retrieve all seeded catalog rooms | INT-01 | PASS |
| DBI-03 | Combined catalog filters | INT-03 | PASS |
| DBI-04 | No matching catalog rooms | INT-04 | PASS |
| DBI-05 | Existing and nonexistent room lookups | INT-16, INT-17 | PASS |
| DBI-06 | Missing-report status | INT-10 | PASS |
| DBI-07 | Expiration at 3599, 3600 and 3601 seconds | INT-11, INT-12, INT-13 | PASS |

DBI-01 initially failed because the repository prioritized
submission timestamps over acceptance order. The production
query was corrected, and the regression test subsequently
passed.

See dec02-test-results.md for defect DEF-01.

These tests establish database-backed component integration.
The corresponding business HTTP integration scenarios
remain pending.

## 14. Database Safety Verification

| Reference ID | Safety scenario | Result |
|---|---|---|
| SAFE-01 | Identical development and test URLs rejected | PASS |
| SAFE-02 | Different URLs targeting the same database rejected | PASS |
| SAFE-03 | Incorrect database identity rejected | PASS |
| SAFE-04 | Valid isolated database connection | PASS |
| SAFE-05 | Cleanup after successful tests | PASS |
| SAFE-06 | Cleanup after intentionally failed test | PASS |

These manual safety verification scenarios are separate
from the 36 permanent regression tests.

The intentionally failing cleanup probe was removed
after successful verification.

## 15. December 2 Combined Regression Suite

| Contribution | Executed | Passed |
|---|---:|---:|
| Adam - Error handling | 4 | 4 |
| Malak - Foundation API | 4 | 4 |
| Raghameena - Status | 6 | 6 |
| Raghameena - Catalog | 9 | 9 |
| Roshan - Repository | 6 | 6 |
| Malak - Database integration | 7 | 7 |
| Total | 36 | 36 |

Implementation commit:
a67c44ba4d3c39531097a90041014032bb1354d6

- Tests failed: 0
- Tests skipped: 0
- Subtests passed: 16
- Warnings: 1
- Execution time: 4.97 seconds
- Statement coverage: 78.49%
- Branch coverage: 65.79%
- Combined coverage: 76.90% (rounded to 77%)

Supporting evidence:

- dec02-test-results.md
- dec02-test-output.txt
- dec02-coverage-totals.json

Business HTTP integration tests INT-01 through INT-20
remain pending or conditional because the required
HTTP endpoints were unavailable during this execution.

The database-backed tests provide supporting evidence,
but they do not replace HTTP-level verification.

## 16. Final Integration Checkpoint — December 2, 2026

Tested commit: `f5b9726876b72e15826e132102d99567fb555093`

### Additional Repository Tests

| ID | Scenario | Oracle | Result |
|---|---|---|---|
| T07 | Report commits after a prior room lookup | A separate connection can read the accepted report before the writer closes | PASS |
| T08 | Acceptance order takes precedence over timestamps | The report with the highest acceptance order is selected even when its timestamp is earlier | PASS |

### Business HTTP Integration Tests

File: `tests/test_api_integration.py`

| ID | Scenario | Cases | Result |
|---|---|---:|---|
| INT-01 | Retrieve all rooms in identifier order | 1 | PASS |
| INT-02 | Building filtering | 1 | PASS |
| INT-03 | Combined AND filtering | 1 | PASS |
| INT-04 | No matching rooms | 1 | PASS |
| INT-05 | Valid Empty and Occupied reports | 2 | PASS |
| INT-06 | Nonexistent room submission | 1 | PASS |
| INT-07 | Invalid, empty and missing observations | 3 | PASS |
| INT-08 | Storage failure and rollback | 1 | PASS |
| INT-09 | Current occupancy and timestamps | 1 | PASS |
| INT-10 | Missing report | 1 | PASS |
| INT-11 | Report age of 3599 seconds | 1 | PASS |
| INT-12 | Report age of 3600 seconds | 1 | PASS |
| INT-13 | Report age of 3601 seconds | 1 | PASS |
| INT-14 | Anonymous reporting and identity rejection | 1 | PASS |
| INT-15 | Latest accepted report determines occupancy | 1 | PASS |
| INT-16 | Existing room details | 1 | PASS |
| INT-17 | Nonexistent room details and occupancy | 2 | PASS |
| INT-18 | Deferred optional filters | 0 | N/A |
| INT-19 | Capacity boundaries and invalid capacity | 7 | PASS |
| INT-20 | Matching and unknown amenities | 2 | PASS |
| Total | | 30 | PASS |

All 19 applicable planned HTTP scenarios were exercised.
INT-18 is not applicable under the current implemented
filter scope.

### Final Combined Suite

- Collected: 68
- Passed: 68
- Failed: 0
- Skipped: 0
- Subtests passed: 16
- Statement coverage: 82.70%
- Branch coverage: 70.83%
- Combined coverage: 81.23%
- Execution time: 20.10 seconds
- Exit code: 0

The six previously documented manual database safety
checks remain separate from the 68 automated test cases.

This checkpoint supersedes earlier pending HTTP integration
statuses and regression totals.

Evidence: `dec02-final-test-results.md`,
`dec02-final-test-output.txt`, and
`dec02-final-coverage-totals.json`.