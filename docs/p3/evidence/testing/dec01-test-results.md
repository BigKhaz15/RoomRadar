# RoomRadar P3 – December 1 Combined Regression Testing

**Owner:** Malak Zaarour
**Date:** December 1, 2026
**Branch:** p3/malak
**Commit tested:** bad0d173c087e60874b45a65425eeeaeadb451d9
**Working tree before execution:** Clean

## 1. Objective

Execute the combined regression suite following the integration
of the catalog component from PR #35 and verify that the new
component does not introduce detected regressions.

## 2. Environment

- Windows
- Python 3.12.10
- pytest 9.2.0
- pytest-cov 7.1.0
- Local Python virtual environment

## 3. Execution Command

```powershell
$env:PYTHONPATH = "src"
python -m pytest tests/ -v --cov=roomradar --cov-branch --cov-report=term-missing
```

## 4. Test Results

| Measurement | Result |
|---|---:|
| Tests collected | 23 |
| Tests passed | 23 |
| Tests failed | 0 |
| Tests skipped | 0 |
| Subtests passed | 16 |
| Warnings | 1 |
| Execution time | 0.53 seconds |
| Exit code | 0 |

### Test Distribution

| Test file | Passed |
|---|---:|
| test_api.py | 4 |
| test_error_handlers.py | 4 |
| test_catalog.py | 9 |
| test_status.py | 6 |
| Total | 23 |

Raw evidence: dec01-test-output.txt

The raw transcript is captured from a separate repeat run.

## 5. Coverage Measurements

| Measurement | Covered | Total | Percentage |
|---|---:|---:|---:|
| Statements | 129 | 139 | 92.8% |
| Branches | 11 | 14 | 78.6% |
| Combined | 140 | 153 | 91.5% |

The coverage tool reports rounded combined coverage of 92%.

### Module Coverage

| Module | Reported coverage |
|---|---:|
| catalog.py | 86% |
| config.py | 0% |
| error_handlers.py | 100% |
| errors.py | 100% |
| main.py | 100% |
| schemas.py | 100% |
| status.py | 100% |

## 6. Comparison With November 29

| Measurement | November 29 | December 1 |
|---|---:|---:|
| Passing tests | 14 | 23 |
| Passing subtests | 8 | 16 |
| Statement coverage | 94.6% | 92.8% |
| Branch coverage | 66.7% | 78.6% |
| Rounded combined coverage | 93% | 92% |

Nine catalog tests were added to the combined suite.

The number of covered statements increased from 105 to 129.
Branch coverage also increased. The slight decrease in overall
coverage reflects the addition of new production code containing
database-backed execution paths that remain untested.

## 7. Failures and Warnings

No test failures were observed.

The existing StarletteDeprecationWarning concerning httpx
remains present. It does not prevent successful test execution.

No new defect issues are required based solely on this run.

## 8. Known Gaps and Limitations

- Actual PostgreSQL repository integration remains unverified.
- Database-backed catalog execution is not covered.
- Database configuration logic remains uncovered.
- Isolated database fixtures and safe cleanup remain pending.
- Business API endpoint integration tests remain pending.
- Exact 3601-second expiration boundary remains untested.
- Python coverage does not measure browser JavaScript behavior.
- Mutation testing has not been performed.

Roshan's database implementation and Adam's business API
endpoints are not yet available in the tested source tree.

The passing suite provides preliminary combined regression
evidence, not verification of the complete application.

## 9. Conclusion

All 23 collected tests passed, including the newly integrated
catalog tests and the existing status, error-handling, and
foundation API tests.

No regressions were detected within the exercised scope.

Further database and API integration testing will be performed
when the required implementations become available.


## 10. Independent Coverage Reproduction

Date: December 2, 2026

During the review of PR #32, Noor reported 90% combined
coverage across 115 statements using Python 3.14.4.

The original December 1 measurement was reproduced in a
separate detached Git worktree at commit:

bad0d173c087e60874b45a65425eeeaeadb451d9

Environment:

- Windows
- Python 3.12.10
- pytest 9.2.0
- pytest-cov 7.1.0
- coverage 7.17.5

| Measurement | Original run | Reproduced run | Reviewer run |
|---|---:|---:|---:|
| Python version | 3.12.10 | 3.12.10 | 3.14.4 |
| Passing tests | 23 | 23 | 23 |
| Passing subtests | 16 | 16 | 16 |
| Total statements | 139 | 139 | 115 |
| Combined coverage | 92% | 92% | 90% |
| Execution time | 0.53s | 0.48s | 0.35s |

The original coverage measurement was successfully
reproduced in the recorded environment.

Both Python environments reported identical passing
test and subtest counts. Differences in interpreter
versions and coverage analysis may contribute to the
different statement counts, but the exact cause has
not been independently established.

Coverage measurements should therefore be interpreted
alongside their recorded interpreter version, tool
versions and source revision.