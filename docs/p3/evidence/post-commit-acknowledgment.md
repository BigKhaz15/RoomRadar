# Post-commit acknowledgment regression check

Date: December 3, 2026
Performed by: Adam Khazem
Environment: Windows, Python 3.12.10, PostgreSQL 17.12.

## Defect

A report could commit successfully, then receive HTTP 503 when the
subsequent occupancy lookup failed. This obscured successful storage.

## Correction

After confirmed commit, a failed occupancy lookup now returns HTTP 201
with the accepted report and occupancy: null.

The browser confirms acceptance and displays "Status unavailable"
without inventing an occupancy value or automatically resubmitting.

## Automated verification

The regression test injects a PostgreSQL read error after acceptance.
It independently checks that exactly one report persisted and that the
response acknowledges that report.

Before correction: failed because HTTP 503 was returned instead of 201.
After correction: the regression test passed.
HTTP integration suite: 31 passed, 1 warning in 13.72 seconds.

The warning concerns the existing TestClient/httpx dependency.

## Browser verification

A temporary browser fetch wrapper replaced occupancy with null in a
successful report response. This simulated the response condition;
it did not cause an actual database outage.

Observed:
- Acceptance message confirmed the report was saved.
- Detail and room-list labels both displayed "Status unavailable".
- Refreshing removed the wrapper.
- Reopening the room displayed "Reported Occupied".

## Scope

This verifies acknowledgment after a confirmed commit and failed status
lookup. It does not resolve an uncertain commit outcome caused by a
connection loss during commit.

src\roomradar\reporting.py           23      7      6      2    69%   34, 40-46
src\roomradar\repository.py          66     16     12      1    78%   13-14, 20-34, 113
src\roomradar\schemas.py             54      0      0      0   100%
src\roomradar\status.py              11      0      4      0   100%
-----------------------------------------------------------------------------
TOTAL                               346     59     48      6    81%
69 passed, 1 warning, 16 subtests passed in 22.35s
(.venv) PS C:\Users\Adamk\Projects\RoomRadar> 