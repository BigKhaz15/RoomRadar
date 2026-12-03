# Final browser edge-case checks

Date: December 3, 2026
Performed by: Adam Khazem
Environment: Windows, Chrome, local FastAPI/PostgreSQL application.

## Changes

- Deduct full request duration from server-supplied remaining lifetime.
- Use performance.now() for browser expiration deadlines.
- Update the submitting room's list status even when another room is selected.
- Preserve selection guards so a report response cannot overwrite another
  room's details or acceptance message.

The timing adjustment is conservative: it can expire a label slightly
early by deducting the full request duration rather than only response
transit time.

## Verification

### Delayed response — PASS

A temporary fetch simulation returned an occupancy response with one
second remaining after a 1.2-second delay.

Observed: label Unknown, remaining_seconds 0, original timestamps retained.
No database records were changed by this simulation.

### Room switch during submission — PASS

Submitted Occupied for DEMO-A-101, delayed the POST response by 1.5 seconds,
and opened DEMO-A-102 before submission completed.

Observed:
- Selected room: DEMO-A-102.
- Displayed details: DEMO-A-102.
- DEMO-A-101 list label: Reported Occupied.
- Acceptance message under DEMO-A-102: empty.

This check submitted one real synthetic demo report.
Temporary fetch wrappers were restored after each check.

## Limits

These focused browser checks do not establish behavior during operating
system sleep or all possible concurrent-request orderings.