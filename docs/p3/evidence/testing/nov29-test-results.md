# RoomRadar P3 – November 29 Combined Test Results

**Author:** Malak Zaarour
**Date:** November 29, 2026
**Branch:** p3/malak
**Commit tested:** 25c47375e0c87a0f0ac10ae43ff486c85b44a7a6
**Working tree before execution:** Clean

## 1. Environment

- Operating system: Windows
- Python: 3.12.10
- pytest: 9.2.0
- pytest-cov: 7.1.0
- coverage: 7.17.5

## 2. Integrated Changes

Raghameena's status component was reviewed, approved, and
merged into main through PR #33.

The p3/malak branch was subsequently synchronized with main.

Newly integrated files:

- src/roomradar/status.py
- tests/test_status.py

## 3. Test Command

```powershell
$env:PYTHONPATH = "src"
python -m pytest tests/ -v --cov=roomradar --cov-branch --cov-report=term-missing --color=no 2>&1 | Tee-Object -FilePath "docs/p3/evidence/testing/nov29-test-output.txt"
```

## 4. Actual Results

| Measurement | Result |
|---|---:|
| Tests collected | 14 |
| Tests passed | 14 |
| Tests failed | 0 |
| Tests skipped | 0 |
| Subtests passed | 8 |
| Warnings | 1 |
| Execution time | 0.31 seconds |

### Test Contributions

| Test owner | Test category | Passed |
|---|---|---:|
| Adam | Error-handler tests | 4 |
| Malak | Foundation API and environment safety tests | 4 |
| Raghameena | Status derivation tests | 6 |
| Total | Combined suite | 14 |

## 5. Coverage Measurements

Measured scope: src/roomradar/

| File | Statements | Missed | Branches | Partial branches | Coverage |
|---|---:|---:|---:|---:|---:|
| __init__.py | 0 | 0 | 0 | 0 | 100% |
| config.py | 6 | 6 | 2 | 0 | 0% |
| error_handlers.py | 22 | 0 | 0 | 0 | 100% |
| errors.py | 3 | 0 | 0 | 0 | 100% |
| main.py | 15 | 0 | 0 | 0 | 100% |
| schemas.py | 54 | 0 | 0 | 0 | 100% |
| status.py | 11 | 0 | 4 | 0 | 100% |
| Total | 111 | 6 | 6 | 0 | 93% |

- Statement coverage: 94.6% (105 of 111)
- Branch coverage: 66.7% (4 of 6)
- Combined coverage: 93% (rounded)

## 6. Comparison with Previous Results

| Measurement | November 28 | November 29 |
|---|---:|---:|
| Tests passed | 8 | 14 |
| Measured statements | 100 | 111 |
| Statement coverage | 93% | 94.6% |
| Branch coverage | 0% | 66.7% |
| Combined coverage | 91% | 93% |

The measured application scope has expanded. These results
therefore represent different versions of the application.

## 7. Assertion Strength

- Test functions inspected: 14
- Tests without assertions: 0
- Exception-only tests: 0
- Mutation testing: Not performed.

All inspected test functions contain explicit assertions.

## 8. Defects and Review Findings

No test failures were observed during this run.

REV-STATUS-01: The exact 3601-second expiration boundary
remains untested. This was classified as a non-blocking
test coverage gap during the review of PR #33.

The existing tests verify expiration immediately before,
exactly at, and substantially beyond the expiration threshold.

## 9. Limitations

- Database configuration code remains uncovered.
- Actual PostgreSQL fixtures and safe cleanup remain pending.
- Catalog filtering and reporting endpoints remain unverified.
- Status component tests do not establish API-level or browser
  expiration behavior.
- Browser JavaScript is outside the measured coverage scope.
- One existing StarletteDeprecationWarning remains.

Coverage is not proof of correctness. These measurements
are preliminary combined-suite results, not final system
verification.

## 10. Supporting Evidence

- nov29-test-output.txt
- meena-status-review.md
- meena-status-review-output.txt
- tests/test_status.py
- Pull request #33
- Draft pull request #32

Personal directory paths were replaced with [PROJECT_ROOT]
in the recorded test transcript.