# Browser expiration check

Tester: Adam Khazem
Branch: p3/adam-ui-expiration
Environment: Windows, local FastAPI server, PostgreSQL 17
Data: Synthetic room DEMO-A-101

## Defect reproduced

With room details closed, the room list continued displaying
Reported Occupied after the report expired. Opening the room
changed its status to Unknown.

## Fix

Added expiration tracking for each listed room and a deadline
recheck when the browser tab becomes visible. Expiration updates
the occupancy label without removing the report timestamp.

## Verification

Created synthetic Occupied reports with two minutes remaining
by setting their submission times to 58 minutes in the past.
The application's 60-minute expiration rule was unchanged.

| Check | Observed result | Outcome |
|---|---|---|
| Refresh once to load the report, keep details closed, and wait without further interaction | List changed from Reported Occupied to Unknown automatically | PASS |
| Load a fresh near-expiration report, switch tabs for over two minutes, then return without refreshing | Room displayed Unknown on return | PASS |

## Limits

These were manual checks performed by Adam.
They do not verify computer sleep, network latency, delayed-response
races, or preservation of the displayed timestamp after this fix.

## AI assistance

ChatGPT assisted with identifying the defect, drafting the fix,
and preparing the test steps. Adam applied the changes and
performed both browser checks.