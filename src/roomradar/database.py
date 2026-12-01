"""PostgreSQL connection management, schema initialization, and idempotent seeding."""

from __future__ import annotations

import os
import sys
from contextlib import contextmanager
from typing import Iterator

import psycopg
from psycopg.rows import dict_row

DEFAULT_DATABASE_URL_ENV = "DATABASE_URL"

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS rooms (
    room_identifier TEXT PRIMARY KEY,
    building TEXT NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity > 0),
    amenities TEXT[] NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS reports (
    report_id BIGSERIAL PRIMARY KEY,
    room_identifier TEXT NOT NULL REFERENCES rooms(room_identifier) ON DELETE CASCADE,
    observation TEXT NOT NULL CHECK (observation IN ('Empty', 'Occupied')),
    submission_time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    acceptance_order BIGINT NOT NULL,
    CONSTRAINT uq_room_acceptance_order UNIQUE (room_identifier, acceptance_order)
);

CREATE INDEX IF NOT EXISTS idx_reports_room_latest
    ON reports (room_identifier, submission_time DESC, acceptance_order DESC);
"""

# Clearly labeled synthetic catalog for development and demonstrations (no PII)
SYNTHETIC_ROOMS = [
    {
        "room_identifier": "DEMO-A-101",
        "building": "Demo Building A",
        "capacity": 4,
        "amenities": ["Whiteboard"],
    },
    {
        "room_identifier": "DEMO-A-102",
        "building": "Demo Building A",
        "capacity": 8,
        "amenities": ["Whiteboard", "Power Outlets"],
    },
    {
        "room_identifier": "DEMO-B-201",
        "building": "Demo Building B",
        "capacity": 6,
        "amenities": ["Quiet Zone", "Power Outlets"],
    },
    {
        "room_identifier": "DEMO-C-301",
        "building": "Demo Building C",
        "capacity": 10,
        "amenities": ["Whiteboard", "Display Screen"],
    },
]


def get_database_url(env_var: str = DEFAULT_DATABASE_URL_ENV) -> str:
    """Read PostgreSQL connection string from environment without hardcoding secrets."""
    url = os.getenv(env_var, "").strip()
    if not url:
        raise RuntimeError(
            f"Missing required environment variable '{env_var}'. "
            "Set it to a valid PostgreSQL connection URI."
        )
    return url


@contextmanager
def get_connection(database_url: str | None = None) -> Iterator[psycopg.Connection]:
    """Yield a per-operation PostgreSQL connection with explicit transaction handling."""
    dsn = database_url or get_database_url()
    conn = psycopg.connect(dsn, row_factory=dict_row, autocommit=False)
    try:
        yield conn
    finally:
        conn.close()


def init_schema(conn: psycopg.Connection) -> None:
    """Create catalog and report tables idempotently."""
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(SCHEMA_SQL)


def seed_synthetic_catalog(conn: psycopg.Connection) -> int:
    """Seed synthetic demo rooms idempotently; returns count of newly inserted rooms."""
    inserted = 0
    insert_sql = """
    INSERT INTO rooms (room_identifier, building, capacity, amenities)
    VALUES (%(room_identifier)s, %(building)s, %(capacity)s, %(amenities)s)
    ON CONFLICT (room_identifier) DO NOTHING;
    """
    with conn.transaction():
        with conn.cursor() as cur:
            for room in SYNTHETIC_ROOMS:
                cur.execute(insert_sql, room)
                inserted += cur.rowcount
    return inserted


def init_and_seed(database_url: str | None = None) -> int:
    """Initialize schema and seed synthetic rooms in a reproducible run."""
    with get_connection(database_url) as conn:
        init_schema(conn)
        return seed_synthetic_catalog(conn)


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    command = args[0] if args else "init-and-seed"
    if command == "init":
        with get_connection() as conn:
            init_schema(conn)
        print("PostgreSQL schema initialized.")
        return 0
    if command == "seed":
        with get_connection() as conn:
            count = seed_synthetic_catalog(conn)
        print(f"Synthetic catalog seeded ({count} new rooms inserted).")
        return 0
    if command == "init-and-seed":
        count = init_and_seed()
        print(f"PostgreSQL schema initialized and seeded ({count} new rooms inserted).")
        return 0

    print(f"Unknown command: {command}. Expected: init | seed | init-and-seed", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
