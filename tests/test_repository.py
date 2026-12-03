"""PostgreSQL integration tests for RoomRadar catalog seeding and atomic report storage."""

from __future__ import annotations

import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import psycopg
import pytest
from psycopg.rows import dict_row

from roomradar.database import SYNTHETIC_ROOMS, init_schema, seed_synthetic_catalog
from roomradar.repository import RoomNotFoundError, RoomRepository


def _get_isolated_test_dsn() -> str:
    test_dsn = os.getenv("TEST_DATABASE_URL", "").strip()
    dev_dsn = os.getenv("DATABASE_URL", "").strip()
    if not test_dsn:
        pytest.skip(
            "TEST_DATABASE_URL is not set; skipping PostgreSQL repository tests."
        )
    if dev_dsn and test_dsn == dev_dsn:
        raise RuntimeError(
            "SAFETY ABORT: TEST_DATABASE_URL matches DATABASE_URL. "
            "Use a separate database for tests."
        )
    return test_dsn


@pytest.fixture()
def pg_conn():
    """Provide a clean schema in an isolated test database for each test."""
    dsn = _get_isolated_test_dsn()
    conn = psycopg.connect(dsn, row_factory=dict_row, autocommit=False)
    try:
        init_schema(conn)
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("TRUNCATE TABLE reports, rooms RESTART IDENTITY CASCADE;")
        yield conn
    finally:
        conn.close()


def test_t01_fresh_init_and_repeatable_seed_no_duplicates(pg_conn):
    """Oracle: ADR-02 / Issue #24 — Fresh DB init and repeatable seed create no duplicates."""
    inserted_first = seed_synthetic_catalog(pg_conn)
    inserted_second = seed_synthetic_catalog(pg_conn)

    assert inserted_first == len(SYNTHETIC_ROOMS)
    assert inserted_second == 0

    repo = RoomRepository(pg_conn)
    rooms = repo.list_rooms()
    assert len(rooms) == len(SYNTHETIC_ROOMS)
    assert [r.room_identifier for r in rooms] == sorted(
        r["room_identifier"] for r in SYNTHETIC_ROOMS
    )
    assert repo.get_room("DEMO-A-101") is not None
    assert repo.get_room("UNKNOWN-ROOM") is None


def test_t02_append_report_retains_fields_and_system_timestamp(pg_conn):
    """Oracle: FR-11 / ADR-02 — Saved reports retain room, observation, timestamp, and order."""
    seed_synthetic_catalog(pg_conn)
    repo = RoomRepository(pg_conn)

    saved = repo.append_report("DEMO-A-101", "Occupied")
    assert saved.room_identifier == "DEMO-A-101"
    assert saved.observation == "Occupied"
    assert saved.acceptance_order == 1
    assert saved.submission_time.tzinfo is not None

    latest = repo.get_latest_report("DEMO-A-101")
    assert latest == saved


def test_t03_equal_timestamp_resolved_by_acceptance_order(pg_conn):
    """Oracle: FR-12 / ADR-02 — Equal submission_time values resolve by acceptance_order."""
    seed_synthetic_catalog(pg_conn)
    repo = RoomRepository(pg_conn)
    tied_timestamp = datetime(2026, 11, 30, 18, 0, 0, tzinfo=timezone.utc)

    first = repo.append_report(
        "DEMO-A-101", "Empty", submission_time_override=tied_timestamp
    )
    second = repo.append_report(
        "DEMO-A-101", "Occupied", submission_time_override=tied_timestamp
    )

    assert first.submission_time == second.submission_time
    assert second.acceptance_order > first.acceptance_order

    latest = repo.get_latest_report("DEMO-A-101")
    assert latest is not None
    assert latest.observation == "Occupied"
    assert latest.acceptance_order == second.acceptance_order


def test_t04_concurrent_reports_same_room_consistent_acceptance_order(pg_conn):
    """Oracle: FR-12 / ADR-02 — Concurrent submissions for the same room get consistent order."""
    seed_synthetic_catalog(pg_conn)
    dsn = _get_isolated_test_dsn()
    worker_count = 8

    def submit_report(idx: int):
        obs = "Occupied" if idx % 2 == 0 else "Empty"
        with psycopg.connect(
            dsn, row_factory=dict_row, autocommit=False
        ) as worker_conn:
            worker_repo = RoomRepository(worker_conn)
            return worker_repo.append_report("DEMO-A-101", obs)

    with ThreadPoolExecutor(max_workers=worker_count) as pool:
        results = list(pool.map(submit_report, range(worker_count)))

    orders = sorted(r.acceptance_order for r in results)
    assert orders == list(range(1, worker_count + 1))

    repo = RoomRepository(pg_conn)
    latest = repo.get_latest_report("DEMO-A-101")
    assert latest is not None
    assert latest.acceptance_order == worker_count


def test_t05_injected_write_failure_rolls_back_without_replacing_prior_report(pg_conn):
    """Oracle: FR-15 / ADR-02 — Failed write before commit rolls back and keeps prior report."""
    seed_synthetic_catalog(pg_conn)
    repo = RoomRepository(pg_conn)

    prior = repo.append_report("DEMO-A-101", "Empty")

    def inject_failure() -> None:
        raise RuntimeError("Simulated database failure before commit")

    with pytest.raises(RuntimeError, match="Simulated database failure"):
        repo.append_report("DEMO-A-101", "Occupied", before_commit_hook=inject_failure)

    latest = repo.get_latest_report("DEMO-A-101")
    assert latest == prior
    assert latest.observation == "Empty"
    assert latest.acceptance_order == 1


def test_t06_missing_room_raises_room_not_found(pg_conn):
    """Oracle: FR-15 — Submitting to an unknown room raises RoomNotFoundError."""
    seed_synthetic_catalog(pg_conn)
    repo = RoomRepository(pg_conn)

    with pytest.raises(RoomNotFoundError):
        repo.append_report("NON-EXISTENT", "Empty")


def test_t07_report_commits_after_prior_room_lookup(pg_conn):
    """A lookup before append must not prevent the report from committing."""
    from roomradar.database import get_connection

    seed_synthetic_catalog(pg_conn)
    dsn = _get_isolated_test_dsn()

    with get_connection(dsn) as conn:
        repo = RoomRepository(conn)
        assert repo.get_room("DEMO-A-101") is not None
        saved = repo.append_report("DEMO-A-101", "Occupied")

        # Another connection must see the report before the writer closes.
        with get_connection(dsn) as reader_conn:
            latest = RoomRepository(reader_conn).get_latest_report("DEMO-A-101")
            assert latest == saved

    # The report must also survive closing the writer connection.
    with get_connection(dsn) as conn:
        latest = RoomRepository(conn).get_latest_report("DEMO-A-101")
        assert latest == saved


def test_t08_acceptance_order_wins_over_timestamp(pg_conn):
    """A later accepted report wins even if its timestamp is earlier."""
    seed_synthetic_catalog(pg_conn)
    repo = RoomRepository(pg_conn)

    first = repo.append_report(
        "DEMO-A-101",
        "Empty",
        submission_time_override=datetime(2026, 12, 1, 18, 5, tzinfo=timezone.utc),
    )
    second = repo.append_report(
        "DEMO-A-101",
        "Occupied",
        submission_time_override=datetime(2026, 12, 1, 18, 4, tzinfo=timezone.utc),
    )

    assert second.acceptance_order > first.acceptance_order
    assert second.submission_time < first.submission_time
    assert repo.get_latest_report("DEMO-A-101") == second
