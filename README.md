# RoomRadar

RoomRadar is a study-room discovery and anonymous occupancy-reporting application developed for CS 3354 at UT Dallas.

The P3 implementation uses HTML, CSS and JavaScript, a Python/FastAPI backend, and PostgreSQL. Its catalog contains four synthetic demonstration rooms, not a verified campus inventory.

## Implemented features

- Browse rooms and view building, capacity and amenities.
- Filter by exact building name, minimum capacity and amenity.
- Combine filters using AND.
- Submit anonymous Empty or Occupied reports.
- Display Reported Empty, Reported Occupied or Unknown.
- Expire reports after 60 minutes while retaining their timestamps.
- Select the latest report by acceptance order.
- Acknowledge reports after database commit.
- Preserve acknowledgment if a subsequent occupancy lookup fails.

RoomRadar does not reserve rooms or guarantee availability.

## Setup and execution

Use the integrated application on `main`.

Prerequisites:
- Git
- Standard Python 3.12
- PostgreSQL 17
- A modern browser

Follow the [setup guide](docs/p3/setup.md) to install dependencies, configure separate development and test databases, initialize the catalog, and start the application.

After startup:
- Application: http://127.0.0.1:8000/
- API documentation: http://127.0.0.1:8000/docs
- Health endpoint: http://127.0.0.1:8000/health

The health endpoint checks API responsiveness, not database readiness.

Never commit credentials or use the development database for automated tests.

## Verification

At implementation commit `9327992097d032c61f66e9751c3a1f2699a7be18`, recorded Windows and macOS runs passed:

- 69 automated tests
- 16 additional subtests
- 0 failures
- 1 TestClient deprecation warning
- 81% displayed combined Python statement-and-branch coverage

These results apply to that tested snapshot. They do not measure browser JavaScript coverage or application performance.

Evidence:
- [Testing instructions](tests/README.md)
- [Test records](docs/p3/evidence/testing/)
- [Final macOS verification](docs/p3/evidence/clean-clone/dec03-macos-verification.md)
- [Browser expiration checks](docs/p3/evidence/browser-expiration-check.md)
- [Stale-response checks](docs/p3/evidence/ui-response-check.md)
- [Final browser timing and room-switch checks](docs/p3/evidence/browser-final-check.md)
- [Post-commit acknowledgment verification](docs/p3/evidence/post-commit-acknowledgment.md)

## Known limitations

- Room data is synthetic, and anonymous observations are not independently verified.
- Browser timing conservatively deducts request duration and may display Unknown slightly early.
- Operating-system sleep/resume behavior is not comprehensively verified.
- Automated browser, sustained-load and comprehensive outage testing remain gaps.
- A lost response can leave submission outcome uncertain; the interface advises checking room status instead of automatically resubmitting.

Accounts, reservations, sensors and campus-system integration are outside scope.

## Project documentation

- [P3 report and supporting documents](docs/p3/)
- [API and service contract](docs/p3/api-contract.md)
- [P1 baseline](docs/p1/)
- [P2 report](docs/p2/RoomRadar_P2.pdf)
- [P2 diagrams](docs/p2/diagrams/)
- [P2 feasibility spike](spikes/README.md)

The SQLite spike is historical P2 feasibility evidence. The P3 application uses PostgreSQL.

## Contributions and reviews

Work from a complete clone on your own branch. Commit under your own identity and open a pull request.

Another teammate must read and merge your PR. Only work merged into `main` before the deadline counts toward submission. Contribution records must cite actual authored commits and relevant PR activity.
