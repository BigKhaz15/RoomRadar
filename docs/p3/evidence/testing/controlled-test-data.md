# RoomRadar P3 – Controlled Test Data and Expected Results

**Author:** Malak Zaarour  
**Date:** November 28, 2026  
**Status:** Prepared for integration testing

## 1. Purpose

Controlled synthetic data provides repeatable test conditions and independently defined expected results. The fixtures are implemented in tests/conftest.py using the shared RoomRecord and ReportRecord models.

## 2. Synthetic Room Catalog

| Room identifier | Building | Capacity | Amenities |
|---|---|---:|---|
| DEMO-A-101 | Demo Building A | 4 | Whiteboard |
| DEMO-A-102 | Demo Building A | 6 | Whiteboard, Monitor |
| DEMO-B-201 | Demo Building B | 2 | Monitor |

## 3. Expected Catalog Results

| Test ID | Filter conditions | Expected room identifiers |
|---|---|---|
| INT-01 | No filters | DEMO-A-101, DEMO-A-102, DEMO-B-201 |
| INT-02 | Building = Demo Building A | DEMO-A-101, DEMO-A-102 |
| INT-02 | Building = Demo Building B | DEMO-B-201 |
| INT-03 | Building A AND Monitor | DEMO-A-102 |
| INT-03 | Building A AND minimum capacity 5 | DEMO-A-102 |
| INT-04 | Nonexistent building | Empty array |
| INT-04 | Building B AND Whiteboard | Empty array |
| INT-19 | Minimum capacity 4 | DEMO-A-101, DEMO-A-102 |
| INT-19 | Minimum capacity 5 | DEMO-A-102 |
| INT-19 | Minimum capacity 7 | Empty array |
| INT-20 | Amenity = Monitor | DEMO-A-102, DEMO-B-201 |
| INT-20 | Nonexistent amenity | Empty array |

Oracle sources: FR-04, FR-06–FR-10 and API contract §§1, 3.

Expected room lists are ordered by room_identifier. Capacity and amenity cases depend on whether these optional filters are implemented.

## 4. Controlled Report Data

- Room identifier: DEMO-A-101
- Observation: Empty
- Submission time: 2026-11-28T17:30:00Z
- Acceptance order: 1
- Fixed current time: 2026-11-28T18:00:00Z
- Expected expiration time: 2026-11-28T18:30:00Z

## 5. Expected Occupancy Results

| Test ID | Report condition | Expected label | Remaining seconds |
|---|---|---|---:|
| INT-09 | Report age of 1800 seconds | Reported Empty | 1800 |
| INT-10 | No report | Unknown | 0 |
| INT-11 | Report age of 3599 seconds | Reported Empty | 1 |
| INT-12 | Report age of 3600 seconds | Unknown | 0 |
| INT-13 | Report age of 3601 seconds | Unknown | 0 |

Missing reports must have null report and expiration timestamps. Expired reports must retain their original timestamps.

Oracle sources: FR-01, FR-05, FR-13, FR-14, ADR-03 and API contract §§2, 7.

## 6. Database Safety and Limitations

The synthetic fixtures currently create Python objects in memory. They do not establish a database connection, insert records, or delete existing data.

Actual PostgreSQL integration requires a dedicated test database and a safe initialization and cleanup procedure coordinated with Roshan.

The expected results in this document are specification-derived test oracles, not observed application results.

Following the addition of these fixtures, the existing foundation suite was executed on November 28, 2026. All seven tests and four subtests passed, with one existing deprecation warning. Execution time was 0.18 seconds.

The new synthetic fixtures have not yet been exercised by business API integration tests. All corresponding integration checks remain pending.