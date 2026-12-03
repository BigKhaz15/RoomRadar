# RoomRadar P3 – Test Partitions and Boundaries

**Author:** Malak Zaarour  
**Date:** November 25, 2026  
**Last updated:** December 2, 2026
**Status:** Component and PostgreSQL integration coverage updated; business HTTP integration pending.

## 1. Objective

Equivalence partitioning and boundary value analysis are used to identify representative test inputs and important edge cases. Expected results are derived from the P2 requirements and the proposed P3 API contract rather than from observed application output.

## 2. Equivalence Partitions

| Input | Partition | Representative input | Expected result | Oracle source | Test coverage |
|---|---|---|---|---|---|
| Room identifier | Existing room | DEMO-A-101 | Room retrieved or report accepted for a valid request | Contract §3 | NONE |
| Room identifier | Nonexistent room | INVALID-ROOM | 404 ROOM_NOT_FOUND; no report stored | Contract §§3–4 | NONE |
| Observation | Valid Empty | Empty | 201; report stored | FR-02, FR-11; Contract §3 | NONE |
| Observation | Valid Occupied | Occupied | 201; report stored | FR-02, FR-11; Contract §3 | NONE |
| Observation | Invalid value | Available | 422 VALIDATION_ERROR; no report stored | Contract §§3–4 | NONE |
| Observation | Empty string | "" | 422 VALIDATION_ERROR | Contract §§3–4 | NONE |
| Observation | Missing field | {} | 422 VALIDATION_ERROR | Contract §§3–4 | NONE |
| Report payload | Anonymous | Observation only | Accepted without identification | FR-02; Contract §§1, 3 | NONE |
| Report payload | Additional identifying field | Observation and username | 422 VALIDATION_ERROR | FR-02; Contract §3 | NONE |
| Report state | Missing report | No stored report | Unknown; null timestamps; zero remaining seconds | FR-01; Contract §2 | NONE |
| Report state | Current report | Report aged 1200 seconds | Corresponding Reported Empty or Reported Occupied label | FR-01, FR-05; Contract §7 | NONE |
| Report state | Expired report | Report aged 4000 seconds | Unknown; retained timestamps; zero remaining seconds | FR-01, FR-13; Contract §§2, 7 | NONE |
| Building filter | No filter | Parameter omitted | All catalog rooms returned | FR-06; Contract §3 | NONE |
| Building filter | Matching building | Demo Building A | Only rooms in the selected building | FR-04; Contract §3 | NONE |
| Building filter | No matching building | Nonexistent Building | 200 with an empty rooms array | FR-10; Contract §3 | NONE |
| Combined filters | Matching criteria | Building A, minimum capacity 4 | Rooms satisfying all active filters | FR-09; Contract §3 | NONE |
| Combined filters | No matching criteria | Building A, minimum capacity 100 | 200 with an empty rooms array | FR-09, FR-10; Contract §3 | NONE |
| Amenity filter | Matching amenity | Whiteboard | Only rooms containing the selected amenity | FR-08; Contract §3 | NONE |
| Amenity filter | Unknown amenity | Nonexistent Amenity | 200 with an empty rooms array | Contract §3 | NONE |
| Optional filter | Deferred functionality | Supplied unsupported filter | 422; filter is not silently ignored | Contract §3 | NONE |
| Storage outcome | Successful commit | Valid report | 201 only after commit | FR-11, FR-15; Contract §3 | NONE |
| Storage outcome | Known storage failure | Injected write failure | 503; no success acknowledgment; previous report preserved | FR-15; Contract §§3–4 | NONE |

## 3. Boundary Value Analysis

### 3.1 Report Expiration

The expiration threshold is 3600 seconds after report submission. Controlled UTC timestamps will be used instead of waiting for reports to expire in real time.

The following cases assume an accepted Empty report.

| Report age | Boundary position | Expected label | Remaining seconds | Timestamp | Component test | API integration test |
|---|---|---|---:|---|---|---|
| 0 seconds | Initial report age | Reported Empty | 3600 | Retained | STAT-03 (remaining time only) | NONE |
| 3599 seconds | Immediately below expiration | Reported Empty | 1 | Retained | STAT-04 (label and remaining time) | NONE |
| 3600 seconds | Exact expiration boundary | Unknown | 0 | Retained | STAT-06 (Occupied report) | NONE |
| 3601 seconds | Immediately above expiration | Unknown | 0 | Retained | NONE | NONE |

Oracle: FR-01, FR-13, FR-14, ADR-03 and API contract §§2, 7.

### 3.2 Minimum Capacity

These cases apply if minimum-capacity filtering is implemented. The proposed controlled fixture contains rooms with capacities of 2, 4, and 6.

| Minimum capacity | Boundary condition | Expected result | Test coverage |
|---|---|---|---|
| 0 | Invalid lower boundary | 422 VALIDATION_ERROR | NONE |
| 1 | Minimum valid input | All three fixture rooms returned | NONE |
| 3 | Below a room capacity of 4 | Rooms with capacities 4 and 6 | NONE |
| 4 | Equal to a room capacity of 4 | Rooms with capacities 4 and 6 | NONE |
| 5 | Above a room capacity of 4 | Only the room with capacity 6 | NONE |
| 7 | Above maximum fixture capacity | 200 with an empty rooms array | NONE |

Oracle: FR-07 and API contract §3.

## 4. Acceptance Ordering

| Condition | Expected result | Test coverage |
|---|---|---|
| One accepted report | Occupancy reflects the accepted report | NONE |
| Two accepted reports | Report with the greater acceptance order determines occupancy | NONE |
| Two reports with identical submission timestamps | Acceptance order determines precedence | NONE |
| Failed subsequent transaction | Previously accepted report remains unchanged | NONE |

Oracle: FR-12, ADR-02 and API contract §7.

PostgreSQL transaction and concurrency verification will be coordinated with Roshan.

## 5. Coverage Status and Limitations

NONE indicates that no P3 integration test has yet been established for the corresponding partition or boundary.

The existing starter tests provide preliminary validation and error-handling evidence through test-only routes but do not establish coverage of the integrated API and database behavior.

Test coverage entries will be updated with stable test IDs as tests are implemented. Optional filtering partitions depend on the final delivered scope. Browser expiration verification will be coordinated with Tien and Jeimy.

All representative room records and input values in this document are proposed synthetic test data.

## 6. November 29 Component Coverage Update

| Partition or condition | Component test | API integration test |
|---|---|---|
| Missing report | STAT-01 | NONE |
| Current Empty report | STAT-02 | NONE |
| Current Occupied report | STAT-02 | NONE |
| Expired report | STAT-06 | NONE |
| Fractional remaining seconds | STAT-05 | NONE |
| Expired timestamp retention | STAT-06 | NONE |
| Exact 3601-second boundary | NONE | NONE |

Raghameena's component tests were reviewed and independently
executed through PR #33. All six test functions passed.

The exact 3601-second boundary remains an acknowledged
coverage gap identified in REV-STATUS-01.

Component coverage does not replace business API integration
coverage. The API integration partitions remain pending.

## 7. December 1 Component Coverage Update

**Test author:** Raghameena Ramasubbu  
**Reviewer:** Malak Zaarour  
**Pull request:** #35  
**Source:** tests/test_catalog.py

### 7.1 Catalog Equivalence Partitions

| Partition or condition | Component test | API integration test |
|---|---|---|
| No active filters | C01 | NONE |
| Existing building | C03 | NONE |
| Nonexistent building | C07 | NONE |
| Incorrect building capitalization | C07 | NONE |
| Matching amenity | C05 | NONE |
| Nonexistent amenity | C07 | NONE |
| Room with no amenities | C05 | NONE |
| Matching building and capacity | C06 | NONE |
| Matching building and amenity | C06 | NONE |
| Matching all three filters | C06 | NONE |
| Combined filters with no matches | C07 | NONE |
| Existing room identifier | C08 | NONE |
| Nonexistent room identifier | C09 | NONE |
| Unordered input catalog | C01, C02 | NONE |

Oracle: API contract §§3, 6.

### 7.2 Minimum-Capacity Boundary Coverage

The catalog component tests use synthetic rooms with
capacities of 3, 4, 6, 8, and 10.

| Condition | Representative input | Expected result | Component test | API integration test |
|---|---|---|---|---|
| Room capacity below threshold | Capacity 3; threshold 4 | Room excluded | C04 | NONE |
| Room capacity equal to threshold | Capacity 4; threshold 4 | Room included | C04 | NONE |
| Room capacity above threshold | Capacity 6; threshold 4 | Room included | C04 | NONE |
| Threshold above maximum capacity | Minimum capacity 11 | Empty list | C07 | NONE |
| Invalid lower boundary | Minimum capacity 0 | 422 VALIDATION_ERROR | NONE | NONE |
| Minimum valid input | Minimum capacity 1 | All fixture rooms returned | NONE | NONE |

Oracle: FR-07 and API contract §3.

These component-level boundary checks supplement the
planned API boundary cases in Section 3.2. They use a
different synthetic catalog and do not replace those cases.

### 7.3 Verification Results

All nine catalog component tests were independently
executed and passed during the review of PR #35.

The December 1 combined regression suite produced:

- Tests collected: 23
- Tests passed: 23
- Tests failed: 0
- Tests skipped: 0
- Subtests passed: 16

Commit tested:
bad0d173c087e60874b45a65425eeeaeadb451d9

Supporting evidence:

- meena-catalog-review.md
- meena-catalog-review-output.txt
- dec01-test-results.md
- dec01-test-output.txt

### 7.4 Remaining Coverage Gaps

- Actual PostgreSQL-backed catalog queries: NONE.
- HTTP-level filter validation: NONE.
- Invalid minimum-capacity API inputs: NONE.
- Database-backed room lookup: NONE.
- Report persistence and transaction rollback: NONE.
- Acceptance-order verification: NONE.
- Exact 3601-second expiration boundary: NONE.
- Browser expiration behavior: Not yet verified.

The catalog tests use an in-memory FakeRepository.
Their successful execution establishes component-level
filtering behavior but does not establish actual database
or HTTP integration.

The planned integration tests remain pending until the
required database and API implementations are available.

## 8. December 2 PostgreSQL Integration Coverage

### 8.1 Database and Component Integration

| Partition or condition | Test evidence | Result | HTTP integration |
|---|---|---|---|
| All seeded rooms | T01, DBI-02 | PASS | NONE |
| Existing room identifier | T01, DBI-05 | PASS | NONE |
| Nonexistent room lookup | T01, DBI-05 | PASS | NONE |
| Nonexistent room report submission | T06 | PASS | NONE |
| Combined matching filters | DBI-03 | PASS | NONE |
| No matching rooms | DBI-04 | PASS | NONE |
| Valid Empty report persistence | T05 | PASS | NONE |
| Valid Occupied report persistence | T02 | PASS | NONE |
| Missing report | DBI-06 | PASS | NONE |
| Failed storage transaction | T05 | PASS | NONE |
| Concurrent report submissions | T04 | PASS | NONE |
| Repeatable database initialization and seeding | T01 | PASS | NONE |

### 8.2 Expiration Boundary Update

| Report age | Expected label | Remaining seconds | Integration evidence | Result |
|---|---|---:|---|---|
| 3599 seconds | Reported Empty | 1 | DBI-07 | PASS |
| 3600 seconds | Unknown | 0 | DBI-07 | PASS |
| 3601 seconds | Unknown | 0 | DBI-07 | PASS |

The exact 3601-second boundary identified during the
November 29 review has now been exercised through
database-backed integration testing.

HTTP and browser expiration behavior remain unverified.

### 8.3 Acceptance Ordering Update

| Condition | Test evidence | Result |
|---|---|---|
| One accepted report | T02 | PASS |
| Equal submission timestamps | T03 | PASS |
| Concurrent accepted reports | T04 | PASS |
| Greater acceptance order with earlier timestamp | DBI-01 | PASS after fix |
| Failed subsequent transaction | T05 | PASS |

DBI-01 initially exposed defect DEF-01. The repository
query was corrected to prioritize acceptance_order.

### 8.4 Database Safety Partitions

| Condition | Evidence | Result |
|---|---|---|
| Identical development and test URLs | SAFE-01 | PASS |
| Different URLs for the same database | SAFE-02 | PASS |
| Incorrect database identity | SAFE-03 | PASS |
| Valid isolated database | SAFE-04 | PASS |
| Cleanup after successful execution | SAFE-05 | PASS |
| Cleanup after failed execution | SAFE-06 | PASS |

### 8.5 Remaining Limitations

- Business HTTP request and response verification: NONE.
- HTTP validation of invalid observations and filters: NONE.
- HTTP acknowledgment after successful database commit: NONE.
- HTTP storage-failure responses: NONE.
- Browser expiration verification: Not verified by this suite.
- Targeted timestamp verification under lock contention: NONE.

All 36 permanent regression tests passed on December 2.

Evidence:

- dec02-test-results.md
- dec02-test-output.txt
- dec02-coverage-totals.json

Database-backed integration evidence does not replace
business HTTP integration or browser verification.

## 9. Final HTTP Partition and Boundary Verification — December 2, 2026

The following partitions and boundaries were exercised
through the actual FastAPI application and isolated
PostgreSQL database.

| Input or condition | Tested partitions and boundaries | Test IDs | Result |
|---|---|---|---|
| Catalog filters | No filters, individual filters, combined filters, no matches | INT-01–04 | PASS |
| Room identifier | Existing and nonexistent room | INT-06, INT-16–17 | PASS |
| Observation | Empty, Occupied, invalid string, empty string, missing field | INT-05, INT-07 | PASS |
| Minimum capacity | 1, 4, 5, 11, 0, -1, nonnumeric | INT-19 | PASS |
| Building | Matching and nonexistent building | INT-02, INT-04 | PASS |
| Amenity | Matching and nonexistent amenity | INT-20 | PASS |
| Report availability | Existing report and missing report | INT-09–10 | PASS |
| Report age | 3599, 3600 and 3601 seconds | INT-11–13 | PASS |
| Identity fields | Valid anonymous payload and rejected extra identity field | INT-14 | PASS |
| Storage outcome | Successful commit and injected storage failure | INT-05, INT-08, T07 | PASS |
| Acceptance order | Sequential reports, equal timestamps, reversed timestamps and concurrent submissions | INT-15, T03–04, T08, DBI-01 | PASS |

### Remaining Limitations

- INT-18 is not applicable under the current filter scope.
- Browser-level behavior is not verified by these tests.
- Timestamp assignment under lock contention has not
  been independently tested with a targeted timing test.
- Sustained workload and performance boundaries were
  not evaluated.
- Additional malformed input combinations and uncovered
  implementation paths may require future testing.

All listed executed HTTP partitions and boundaries passed
at commit `f5b9726876b72e15826e132102d99567fb555093`.