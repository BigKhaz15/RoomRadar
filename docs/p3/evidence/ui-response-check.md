# UI response-order checks

Tester: Adam Khazem
Environment: Windows, browser DevTools with 3G throttling,
local FastAPI server and PostgreSQL.
Integrated test commit: 5150b9b
Test branch: integration/ui-response-check

## Changes

Added request-version and room-selection checks so obsolete
responses cannot replace the current room details, occupancy,
submission message, or filter results.

Changing filters closes the previous room details.

## Manual results

| Check | Observed result | Outcome |
|---|---|---|
| Open a room, then click Clear | Details closed and the full catalog appeared | PASS |
| Select DEMO-A-101, then DEMO-A-102 before loading finishes | Details stayed on DEMO-A-102 after both requests completed | PASS |
| Apply minimum capacity 100, then immediately Clear | All four rooms remained visible after both requests completed | PASS |
| Submit Empty for DEMO-A-101, then immediately select DEMO-A-102 | Details stayed on DEMO-A-102 without showing A-101's submission confirmation | PASS |

## Limits

Manual throttling exercises overlapping requests but does not
guarantee every possible response-completion order.
These checks are not an exhaustive automated concurrency test.

## AI assistance

ChatGPT assisted with code changes and test instructions.
Adam applied the changes and performed the recorded checks.