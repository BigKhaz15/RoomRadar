# RoomRadar Application

The integrated P3 application uses HTML, CSS and JavaScript, a
Python/FastAPI backend, and PostgreSQL persistence.

## Source map

All application files are under roomradar/:

- main.py — creates the FastAPI application and serves the browser interface.
- api.py — room-list, room-detail, occupancy and report endpoints.
- schemas.py — shared request and response models.
- errors.py and error_handlers.py — application exceptions and safe HTTP errors.
- catalog.py — room lookup and combined building, capacity and amenity filters.
- reporting.py — report validation and acceptance coordination.
- status.py — occupancy derivation and the 60-minute expiration rule.
- database.py — PostgreSQL connections, schema initialization and synthetic seeds.
- repository.py — catalog queries and transactional report storage.
- static/ — browser HTML, CSS and JavaScript.

The dev-mock files under static/ support isolated frontend checks.
They are not evidence that the PostgreSQL-backed application works.

## Run and test

Use the integrated application on main.

- [Setup guide](../docs/p3/setup.md)
- [API contract](../docs/p3/api-contract.md)
- [Testing instructions](../tests/README.md)
- [Verification evidence](../docs/p3/evidence/)

The catalog contains synthetic demonstration rooms. Reports are anonymous
observations, not reservations or guaranteed availability.

## Design and limitations

The application follows the P2 browser, API, service and repository
structure. Implementation refinements and known limitations are
documented in the P3 report and API contract.

The code under /spikes is historical P2 feasibility evidence.
It is separate from the P3 application.
