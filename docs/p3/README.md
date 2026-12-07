# P3 — Final System, Testing, Report, and Demo

P3 implements RoomRadar’s browser interface, FastAPI services and
PostgreSQL persistence, building on the P2 baseline under docs/p2/.

## Application and verification

The integrated application is on main.

- [Setup and execution](setup.md)
- [API and service contract](api-contract.md)
- [Application source](../../src/roomradar/)
- [Testing instructions](../../tests/README.md)
- [Testing evidence](evidence/testing/)
- [Final macOS verification](evidence/clean-clone/dec03-macos-verification.md)
- [Browser verification](evidence/browser-final-check.md)

The catalog contains synthetic demonstration rooms.
Recorded results apply to the commits identified in each evidence file.

## Shared report and contribution evidence

The team edits one complete shared Google Doc and commits report
snapshots in this directory. The document’s cover identifies its version.

Individual contribution records must cite actual authored commits and
relevant pull requests. Google Docs history, chat messages and a
coordinator’s upload do not replace individual repository evidence.

Each member must verify their own contribution statement and AI-use
disclosure. Do not attribute the same authored commit to multiple members.

## Repository workflow

Work from a complete clone on your own branch.

Commit under your own identity using your university email, and open
a pull request linked to the relevant assignment issue.

Another teammate must read and merge the PR. Authors must not merge
their own pull requests. Record the checks actually performed and any
findings; do not claim verification that was not done.

Only work merged into main before the deadline counts toward submission.

## Final submission

Before submission:

- Complete and review the report.
- Remove template instructions and unresolved placeholders.
- Export the report as a PDF and inspect it on another computer.
- Commit the final editable report and PDF through a reviewed PR.
- Identify the final release tag or commit in the report.
- Confirm that the instructor can access the repository.
- Upload the actual PDF to the course submission page, not a link.

Submission deadline: December 9, 2026, at 11:59 PM Central.

P2 spike results remain historical feasibility evidence and must not
be presented as P3 application test results.
