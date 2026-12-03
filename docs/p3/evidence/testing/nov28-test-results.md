# RoomRadar P3 – November 28 Testing Results

**Author:** Malak Zaarour  
**Date:** November 28, 2026  
**Branch:** p3/malak  
**Status:** Preliminary foundation verification with uncommitted fixture and test changes.

## 1. Environment

- Operating system: Windows
- Python: 3.12.10
- pytest: 9.2.0
- pytest-cov: 7.1.0
- coverage: 7.17.5

## 2. Changes Introduced

- Added reusable synthetic room records.
- Added a controlled report fixture.
- Added a fixed UTC timestamp fixture.
- Updated the foundation client fixture to temporarily remove DATABASE_URL.
- Implemented API-004 to verify database environment safety.
- Documented controlled test data and specification-derived expected results.
- Updated the test inventory.

## 3. Test Commands

```powershell
$env:PYTHONPATH = "src"
python -m pytest tests/ -v
python -m pytest tests/ -v --cov=roomradar --cov-branch --cov-report=term-missing
```

## 4. Actual Results

| Measurement | Result |
|---|---|
| Tests collected | 8 |
| Tests passed | 8 |
| Tests failed | 0 |
| Tests skipped | 0 |
| Subtests passed | 4 |
| Warnings | 1 |
| Execution time without coverage | 0.20 seconds |
| Execution time with coverage | 0.36 seconds |

## 5. Coverage Measurements

Measured scope: src/roomradar/

| File | Statements | Missed | Branches | Partial branches | Reported coverage |
|---|---:|---:|---:|---:|---:|
| __init__.py | 0 | 0 | 0 | 0 | 100% |
| config.py | 6 | 6 | 2 | 0 | 0% |
| error_handlers.py | 22 | 0 | 0 | 0 | 100% |
| errors.py | 3 | 0 | 0 | 0 | 100% |
| main.py | 15 | 0 | 0 | 0 | 100% |
| schemas.py | 54 | 1 | 0 | 0 | 98% |
| Total | 100 | 7 | 2 | 0 | 91% |

- Statement coverage: 93%
- Branch coverage: 0%
- Combined coverage: 91%

## 6. Assertion Strength

- Tests inspected: 8
- Tests without assertions: 0
- Tests that only check that no exception occurred: 0
- Mutation testing: Not performed.

## 7. Interpretation

All existing tests continue to pass following the introduction of additional synthetic fixtures and the preliminary database environment safeguard.

Coverage remains unchanged compared with the November 26 foundation measurements because the additional safety test primarily verifies fixture behavior rather than uncovered application code.

## 8. Warnings and Limitations

The existing StarletteDeprecationWarning concerning httpx and TestClient remains.

API-004 verifies temporary removal of DATABASE_URL during foundation testing. It does not prove complete database isolation, environment restoration, or safe database cleanup.

The synthetic room and report fixtures have not yet been exercised by business API integration tests.

Actual PostgreSQL transactions, catalog filtering, report persistence, occupancy expiration, and browser behavior remain unverified.

The measured coverage applies only to the current Python application foundation.

A subsequent verification run will record the exact committed version of these changes.

## 9. Supporting Evidence

- tests/conftest.py
- tests/test_api.py
- docs/p3/evidence/testing/controlled-test-data.md
- docs/p3/evidence/testing/test-inventory.md
- Draft PR #32
- Assignment issue #27

## 10. Committed-Code Verification

**Date:** November 28, 2026  
**Branch:** p3/malak  
**Commit tested:** d0297d04abcdf144a49efeff6ff69925e2ca92d5  
**Working tree before execution:** Clean

### Command

```powershell
$env:PYTHONPATH = "src"
python -m pytest tests/ -v --cov=roomradar --cov-branch --cov-report=term-missing --color=no 2>&1 | Tee-Object -FilePath "docs/p3/evidence/testing/nov28-test-output.txt"
```

### Actual Results

- Tests collected: 8
- Tests passed: 8
- Tests failed: 0
- Tests skipped: 0
- Subtests passed: 4
- Warnings: 1
- Execution time: 0.35 seconds
- Exit code: 0
- Statement coverage: 93%
- Branch coverage: 0%
- Combined coverage: 91%

Raw evidence: `docs/p3/evidence/testing/nov28-test-output.txt`

The raw transcript was converted to UTF-8, and personal directory paths were replaced with [PROJECT_ROOT]. Actual test results remain unchanged.

The committed-code verification reproduces the preliminary foundation results. No regression failures were observed.

Actual PostgreSQL isolation, safe database cleanup, and business API integration remain unverified. The synthetic data fixtures are prepared but have not yet been exercised by business API tests.