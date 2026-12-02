"""Room catalog lookup and filtering.

Oracles: docs/p3/api-contract.md section 3 (GET /api/rooms filters) and
section 6 (catalog.py interface); P2 requirements FR-01 and FR-03 to FR-10.
"""

from __future__ import annotations

from contextlib import contextmanager

from roomradar.schemas import RoomRecord


@contextmanager
def _use_repository(repository=None):
    """Yield the given repository, or open a database-backed one for this call."""
    if repository is not None:
        yield repository
        return

    # Imported here rather than at the top so that the filtering rules and
    # their unit tests run without PostgreSQL or psycopg installed.
    from roomradar.database import get_connection
    from roomradar.repository import RoomRepository

    with get_connection() as conn:
        yield RoomRepository(conn)


def _matches(
    room: RoomRecord,
    building: str | None,
    minimum_capacity: int | None,
    amenity: str | None,
) -> bool:
    """True when the room satisfies every active filter (AND)."""
    if building is not None and room.building != building:
        return False
    if minimum_capacity is not None and room.capacity < minimum_capacity:
        return False
    if amenity is not None and amenity not in room.amenities:
        return False
    return True


def find_rooms(
    building: str | None = None,
    minimum_capacity: int | None = None,
    amenity: str | None = None,
    *,
    repository=None,
) -> list[RoomRecord]:
    """Return catalog rooms matching every supplied filter, ordered by identifier.

    No filters returns every room. No matches returns an empty list.
    """
    with _use_repository(repository) as repo:
        rooms = repo.list_rooms()

    matches = [
        room
        for room in rooms
        if _matches(room, building, minimum_capacity, amenity)
    ]
    return sorted(matches, key=lambda room: room.room_identifier)


def find_room(room_identifier: str, *, repository=None) -> RoomRecord | None:
    """Return the selected room, or None when it is not in the catalog."""
    with _use_repository(repository) as repo:
        return repo.get_room(room_identifier)
