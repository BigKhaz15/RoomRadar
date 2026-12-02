"""PostgreSQL repository for room catalog lookups and atomic occupancy report storage."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Literal, Optional

import psycopg

try:
    from roomradar.errors import RoomNotFoundError  # type: ignore[import-not-found]
except ImportError:
    class RoomNotFoundError(ValueError):
        """Fallback when roomradar.errors is not yet merged."""


try:
    from roomradar.schemas import ReportRecord, RoomRecord  # type: ignore[import-not-found]
except ImportError:
    @dataclass(frozen=True)
    class RoomRecord:
        room_identifier: str
        building: str
        capacity: int
        amenities: list[str]


    @dataclass(frozen=True)
    class ReportRecord:
        room_identifier: str
        observation: Literal["Empty", "Occupied"]
        submission_time: datetime
        acceptance_order: int


class RoomRepository:
    """PostgreSQL-backed repository implementing the §6 repository contract."""

    def __init__(self, conn: psycopg.Connection) -> None:
        self._conn = conn

    def list_rooms(self) -> list[RoomRecord]:
        """Return all catalog rooms ordered by room_identifier."""
        sql = """
        SELECT room_identifier, building, capacity, amenities
        FROM rooms
        ORDER BY room_identifier ASC;
        """
        with self._conn.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall()
        return [
            RoomRecord(
                room_identifier=row["room_identifier"],
                building=row["building"],
                capacity=row["capacity"],
                amenities=list(row["amenities"]),
            )
            for row in rows
        ]

    def get_room(self, room_identifier: str) -> Optional[RoomRecord]:
        """Return a single room by room_identifier, or None if not found."""
        sql = """
        SELECT room_identifier, building, capacity, amenities
        FROM rooms
        WHERE room_identifier = %s;
        """
        with self._conn.cursor() as cur:
            cur.execute(sql, (room_identifier,))
            row = cur.fetchone()
        if row is None:
            return None
        return RoomRecord(
            room_identifier=row["room_identifier"],
            building=row["building"],
            capacity=row["capacity"],
            amenities=list(row["amenities"]),
        )

    def get_latest_report(self, room_identifier: str) -> Optional[ReportRecord]:
        """Return latest accepted report for a room, breaking equal timestamps by acceptance_order."""
        sql = """
        SELECT room_identifier, observation, submission_time, acceptance_order
        FROM reports
        WHERE room_identifier = %s
        ORDER BY submission_time DESC, acceptance_order DESC
        LIMIT 1;
        """
        with self._conn.cursor() as cur:
            cur.execute(sql, (room_identifier,))
            row = cur.fetchone()
        if row is None:
            return None
        return ReportRecord(
            room_identifier=row["room_identifier"],
            observation=row["observation"],
            submission_time=row["submission_time"],
            acceptance_order=row["acceptance_order"],
        )

    def append_report(
        self,
        room_identifier: str,
        observation: str,
        *,
        submission_time_override: datetime | None = None,
        before_commit_hook: Callable[[], None] | None = None,
    ) -> ReportRecord:
        """Atomically append a report under a per-room transaction lock; return only after commit."""
        if observation not in ("Empty", "Occupied"):
            raise ValueError(f"Invalid observation: {observation!r}")

        with self._conn.transaction():
            with self._conn.cursor() as cur:
                # Acquire row lock on the target room to serialize concurrent writers per room
                cur.execute(
                    "SELECT room_identifier FROM rooms WHERE room_identifier = %s FOR UPDATE;",
                    (room_identifier,),
                )
                if cur.fetchone() is None:
                    raise RoomNotFoundError(f"Unknown room_identifier: {room_identifier}")

                # Compute next strictly increasing acceptance_order after acquiring the lock
                cur.execute(
                    "SELECT COALESCE(MAX(acceptance_order), 0) + 1 AS next_order "
                    "FROM reports WHERE room_identifier = %s;",
                    (room_identifier,),
                )
                next_order = int(cur.fetchone()["next_order"])

                if submission_time_override is None:
                    cur.execute(
                        """
                        INSERT INTO reports (
                            room_identifier, observation, submission_time, acceptance_order
                        )
                        VALUES (%s, %s, NOW(), %s)
                        RETURNING room_identifier, observation, submission_time, acceptance_order;
                        """,
                        (room_identifier, observation, next_order),
                    )
                else:
                    cur.execute(
                        """
                        INSERT INTO reports (
                            room_identifier, observation, submission_time, acceptance_order
                        )
                        VALUES (%s, %s, %s, %s)
                        RETURNING room_identifier, observation, submission_time, acceptance_order;
                        """,
                        (room_identifier, observation, submission_time_override, next_order),
                    )
                row = cur.fetchone()

                if before_commit_hook is not None:
                    before_commit_hook()

        return ReportRecord(
            room_identifier=row["room_identifier"],
            observation=row["observation"],
            submission_time=row["submission_time"],
            acceptance_order=row["acceptance_order"],
        )
