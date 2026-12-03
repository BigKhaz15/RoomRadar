Final macOS clean-clone verification
Verifier: Jeimy Rodriguez
Date: December 3, 2026
Tested commit: 9327992097d032c61f66e9751c3a1f2699a7be18

Environment and setup
macOS 27.2.1
Python 3.12.16
PostgreSQL 17.12 (Homebrew)
Fresh clone in RoomRadar-final-check with a new virtual environment.
Installed requirements-dev.txt; pip check reported no broken requirements.
Reused existing local development and test databases.
Configured roomradar_test_user and ownership of the test database tables.
Adam provided step-by-step setup guidance; Jeimy executed the commands and browser checks on her Mac.

Automated results
Command:
python -m pytest tests/ -q --cov=roomradar --cov-branch --cov-report=term-missing

69 tests passed, 16 subtests passed, 1 warning.
Displayed combined coverage: 81%.
The warning concerns Starlette TestClient's deprecated httpx integration.

Browser results
PASS: Four demo rooms appeared.
PASS: Demo Building A combined with minimum capacity 5 returned only DEMO-A-102.
PASS: Clear restored the room list.
PASS: An Occupied submission showed Report accepted and Reported Occupied.
PASS: Refreshing and reopening the room retained the report.

Evidence and recording limitation
See dec03-macos-transcript.txt for the captured test output, server requests,
and manual results. The earlier clone and dependency-installation output
was not retained in this recording; those steps were shown in screenshots
shared with the coordinator. This is a fresh-checkout verification using
an existing PostgreSQL installation, not a clean operating-system install.
