"""Shared fixtures for RoomRadar integration testing."""

import os
from datetime import datetime, timezone

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg.rows import dict_row

from roomradar.schemas import RoomRecord, ReportRecord


@pytest.fixture
def client(monkeypatch):
    """Provide a database-free client for foundation API tests."""

    # Prevent these tests from using an existing database URL.
    monkeypatch.delenv("DATABASE_URL", raising=False)

    from roomradar.main import app

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_rooms():
    """Provide controlled synthetic catalog records."""
    return [
        RoomRecord(
            room_identifier="DEMO-A-101",
            building="Demo Building A",
            capacity=4,
            amenities=["Whiteboard"],
        ),
        RoomRecord(
            room_identifier="DEMO-A-102",
            building="Demo Building A",
            capacity=6,
            amenities=["Whiteboard", "Monitor"],
        ),
        RoomRecord(
            room_identifier="DEMO-B-201",
            building="Demo Building B",
            capacity=2,
            amenities=["Monitor"],
        ),
    ]


@pytest.fixture
def fixed_now():
    """Provide a deterministic UTC time for expiration tests."""
    return datetime(2026, 11, 28, 18, 0, 0, tzinfo=timezone.utc)


@pytest.fixture
def sample_report():
    """Provide a synthetic accepted occupancy report."""
    return ReportRecord(
        room_identifier="DEMO-A-101",
        observation="Empty",
        submission_time=datetime(
            2026, 11, 28, 17, 30, 0, tzinfo=timezone.utc
        ),
        acceptance_order=1,
    )


def verify_test_database(conn):
    """Reject unsafe database connections before modifying data."""

    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT current_database() AS database_name,
                   current_user AS user_name
            """
        )
        identity = cur.fetchone()

    if identity["database_name"] != "roomradar_test":
        raise RuntimeError(
            "SAFETY ABORT: Connected database is not roomradar_test."
        )

    if identity["user_name"] != "roomradar_test_user":
        raise RuntimeError(
            "SAFETY ABORT: Connection does not use the dedicated test role."
        )


def get_database_identity(conn):
    """Return the connected server and database identity."""

    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT current_database() AS database_name,
                   inet_server_addr() AS server_address,
                   inet_server_port() AS server_port
            """
        )
        identity = cur.fetchone()

    return (
        identity["database_name"],
        identity["server_address"],
        identity["server_port"],
    )


@pytest.fixture
def test_database_url():
    """Require and validate an explicitly isolated database URL."""

    test_dsn = os.getenv("TEST_DATABASE_URL", "").strip()
    dev_dsn = os.getenv("DATABASE_URL", "").strip()

    if not test_dsn:
        pytest.skip(
            "TEST_DATABASE_URL is not set; "
            "skipping PostgreSQL integration tests."
        )

    if dev_dsn and test_dsn == dev_dsn:
        raise RuntimeError(
            "SAFETY ABORT: TEST_DATABASE_URL matches DATABASE_URL."
        )

    with psycopg.connect(
        test_dsn,
        row_factory=dict_row,
        autocommit=True,
    ) as conn:
        verify_test_database(conn)
        test_identity = get_database_identity(conn)

    if dev_dsn:
        with psycopg.connect(
            dev_dsn,
            row_factory=dict_row,
            autocommit=True,
        ) as dev_conn:
            dev_identity = get_database_identity(dev_conn)

        if test_identity == dev_identity:
            raise RuntimeError(
                "SAFETY ABORT: Test and development URLs "
                "connect to the same database."
            )

    return test_dsn


def reset_test_database(conn):
    """Clear synthetic test records only in the verified database."""

    conn.rollback()

    with conn.transaction():
        verify_test_database(conn)

        with conn.cursor() as cur:
            cur.execute(
                "TRUNCATE TABLE public.reports, public.rooms "
                "RESTART IDENTITY;"
            )


@pytest.fixture
def pg_conn(test_database_url):
    """Provide a clean PostgreSQL test database for each test."""

    from roomradar.database import init_schema

    conn = psycopg.connect(
        test_database_url,
        row_factory=dict_row,
        autocommit=False,
    )

    prepared = False

    try:
        with conn.transaction():
            verify_test_database(conn)

            with conn.cursor() as cur:
                cur.execute("SET search_path TO public;")

        init_schema(conn)
        reset_test_database(conn)
        prepared = True

        yield conn

    finally:
        try:
            if prepared:
                reset_test_database(conn)
        finally:
            conn.close()


@pytest.fixture
def seeded_pg_conn(pg_conn):
    """Provide an isolated database containing synthetic rooms."""

    from roomradar.database import seed_synthetic_catalog

    seed_synthetic_catalog(pg_conn)
    return pg_conn


@pytest.fixture
def db_client(seeded_pg_conn, test_database_url, monkeypatch):
    """Provide an HTTP client backed by the isolated test database."""

    monkeypatch.setenv("DATABASE_URL", test_database_url)

    from roomradar.main import app

    with TestClient(app) as test_client:
        yield test_client