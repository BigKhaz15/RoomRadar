"""Integration tests for RoomRadar database-backed behavior."""

from datetime import datetime, timezone
from datetime import timedelta

from roomradar.catalog import find_room, find_rooms
from roomradar.status import derive_status
from roomradar.repository import RoomRepository


def test_int_015_latest_report_follows_acceptance_order(seeded_pg_conn):
    """Oracle: FR-12, ADR-02 and API contract section 7."""

    repo = RoomRepository(seeded_pg_conn)

    first = repo.append_report(
        "DEMO-A-101",
        "Empty",
        submission_time_override=datetime(
            2026, 12, 2, 18, 0, 0, tzinfo=timezone.utc
        ),
    )

    second = repo.append_report(
        "DEMO-A-101",
        "Occupied",
        submission_time_override=datetime(
            2026, 12, 2, 17, 59, 59, tzinfo=timezone.utc
        ),
    )

    assert second.acceptance_order > first.acceptance_order
    assert second.submission_time < first.submission_time

    latest = repo.get_latest_report("DEMO-A-101")

    assert latest is not None
    assert latest.acceptance_order == second.acceptance_order
    assert latest.observation == "Occupied"


def test_catalog_returns_all_seeded_rooms(seeded_pg_conn):
    repo = RoomRepository(seeded_pg_conn)

    rooms = find_rooms(repository=repo)

    assert [room.room_identifier for room in rooms] == [
        "DEMO-A-101",
        "DEMO-A-102",
        "DEMO-B-201",
        "DEMO-C-301",
    ]


def test_catalog_combined_filters(seeded_pg_conn):
    repo = RoomRepository(seeded_pg_conn)

    rooms = find_rooms(
        building="Demo Building A",
        minimum_capacity=5,
        amenity="Whiteboard",
        repository=repo,
    )

    assert [room.room_identifier for room in rooms] == [
        "DEMO-A-102"
    ]


def test_catalog_no_matching_rooms(seeded_pg_conn):
    repo = RoomRepository(seeded_pg_conn)

    assert find_rooms(
        building="Nonexistent Building",
        repository=repo,
    ) == []


def test_catalog_room_lookup(seeded_pg_conn):
    repo = RoomRepository(seeded_pg_conn)

    room = find_room("DEMO-A-101", repository=repo)

    assert room is not None
    assert room.room_identifier == "DEMO-A-101"
    assert room.building == "Demo Building A"
    assert room.capacity == 4
    assert room.amenities == ["Whiteboard"]

    assert find_room("INVALID-ROOM", repository=repo) is None


def test_missing_report_status(seeded_pg_conn, fixed_now):
    repo = RoomRepository(seeded_pg_conn)

    report = repo.get_latest_report("DEMO-A-101")
    assert report is None

    status = derive_status(report, fixed_now)

    assert status.label == "Unknown"
    assert status.latest_report_time is None
    assert status.expires_at is None
    assert status.remaining_seconds == 0


def test_report_status_expiration_boundaries(
    seeded_pg_conn, fixed_now
):
    repo = RoomRepository(seeded_pg_conn)

    repo.append_report(
        "DEMO-A-101",
        "Empty",
        submission_time_override=fixed_now,
    )

    report = repo.get_latest_report("DEMO-A-101")
    assert report is not None

    for age, expected_label, expected_remaining in [
        (3599, "Reported Empty", 1),
        (3600, "Unknown", 0),
        (3601, "Unknown", 0),
    ]:
        status = derive_status(
            report,
            fixed_now + timedelta(seconds=age),
        )

        assert status.label == expected_label
        assert status.remaining_seconds == expected_remaining
        assert status.latest_report_time == fixed_now
        assert status.expires_at == (
            fixed_now + timedelta(seconds=3600)
        )
