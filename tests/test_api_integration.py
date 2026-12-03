"""Business HTTP integration tests using isolated PostgreSQL storage."""

from datetime import datetime, timedelta, timezone

import psycopg
import pytest

from roomradar.repository import RoomRepository


def room_ids(response):
    return [room["room_identifier"] for room in response.json()["rooms"]]


def parse_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def report_count(conn):
    return conn.execute("SELECT COUNT(*) AS total FROM public.reports").fetchone()[
        "total"
    ]


def assert_error(response, status_code, error_code):
    assert response.status_code == status_code
    assert response.json()["error"]["code"] == error_code
    assert response.json()["error"]["message"]


def test_int_01_all_rooms(db_client):
    """Oracle: FR-06; API contract section 3."""

    response = db_client.get("/api/rooms")

    assert response.status_code == 200
    assert room_ids(response) == [
        "DEMO-A-101",
        "DEMO-A-102",
        "DEMO-B-201",
        "DEMO-C-301",
    ]

    for room in response.json()["rooms"]:
        assert room["occupancy"]["label"] == "Unknown"


def test_int_02_building_filter(db_client):
    """Oracle: FR-04; API contract section 3."""

    response = db_client.get(
        "/api/rooms",
        params={"building": "Demo Building A"},
    )

    assert response.status_code == 200
    assert room_ids(response) == ["DEMO-A-101", "DEMO-A-102"]


def test_int_03_combined_filters(db_client):
    """Oracle: FR-09; API contract section 3."""

    response = db_client.get(
        "/api/rooms",
        params={
            "building": "Demo Building A",
            "minimum_capacity": 5,
            "amenity": "Whiteboard",
        },
    )

    assert response.status_code == 200
    assert room_ids(response) == ["DEMO-A-102"]


def test_int_04_no_matching_rooms(db_client):
    """Oracle: FR-10; API contract section 3."""

    response = db_client.get(
        "/api/rooms",
        params={"building": "Nonexistent Building"},
    )

    assert response.status_code == 200
    assert response.json()["rooms"] == []


@pytest.mark.parametrize("observation", ["Empty", "Occupied"])
def test_int_05_valid_report_submission(db_client, seeded_pg_conn, observation):
    """Oracle: FR-02, FR-11, FR-15; ADR-02."""

    response = db_client.post(
        "/api/rooms/DEMO-A-101/reports",
        json={"observation": observation},
    )

    assert response.status_code == 201

    body = response.json()
    assert body["message"] == "Report accepted"
    assert body["room_identifier"] == "DEMO-A-101"
    assert body["accepted_report"]["observation"] == observation
    assert body["accepted_report"]["acceptance_order"] == 1
    assert body["occupancy"]["label"] == f"Reported {observation}"

    saved = RoomRepository(seeded_pg_conn).get_latest_report("DEMO-A-101")

    assert saved is not None
    assert saved.observation == observation
    assert saved.acceptance_order == 1
    assert saved.submission_time == parse_time(
        body["accepted_report"]["submission_time"]
    )
    assert report_count(seeded_pg_conn) == 1


def test_int_06_unknown_room_submission(db_client, seeded_pg_conn):
    """Oracle: API contract sections 3 and 4."""

    response = db_client.post(
        "/api/rooms/INVALID-ROOM/reports",
        json={"observation": "Empty"},
    )

    assert_error(response, 404, "ROOM_NOT_FOUND")
    assert report_count(seeded_pg_conn) == 0


@pytest.mark.parametrize(
    "payload",
    [
        {"observation": "Available"},
        {"observation": ""},
        {},
    ],
)
def test_int_07_invalid_observation(db_client, seeded_pg_conn, payload):
    """Oracle: API contract sections 3 and 4."""

    response = db_client.post(
        "/api/rooms/DEMO-A-101/reports",
        json=payload,
    )

    assert_error(response, 422, "VALIDATION_ERROR")
    assert report_count(seeded_pg_conn) == 0


def test_int_08_storage_failure(db_client, seeded_pg_conn, monkeypatch):
    """Oracle: FR-15; ADR-02; API contract sections 3 and 4."""

    repo = RoomRepository(seeded_pg_conn)
    prior = repo.append_report("DEMO-A-101", "Empty")

    original_append = RoomRepository.append_report

    def inject_failure():
        raise psycopg.OperationalError("Synthetic write failure")

    def failing_append(self, room_identifier, observation):
        return original_append(
            self,
            room_identifier,
            observation,
            before_commit_hook=inject_failure,
        )

    monkeypatch.setattr(RoomRepository, "append_report", failing_append)

    response = db_client.post(
        "/api/rooms/DEMO-A-101/reports",
        json={"observation": "Occupied"},
    )

    assert_error(response, 503, "STORAGE_UNAVAILABLE")
    assert "accepted_report" not in response.json()
    assert "Synthetic write failure" not in response.text
    assert repo.get_latest_report("DEMO-A-101") == prior
    assert report_count(seeded_pg_conn) == 1


def test_int_09_current_occupancy(db_client, seeded_pg_conn):
    """Oracle: FR-01, FR-05, FR-13; ADR-03."""

    saved = RoomRepository(seeded_pg_conn).append_report("DEMO-A-101", "Occupied")

    response = db_client.get("/api/rooms/DEMO-A-101/occupancy")

    assert response.status_code == 200

    body = response.json()
    occupancy = body["occupancy"]

    assert body["room_identifier"] == "DEMO-A-101"
    assert occupancy["label"] == "Reported Occupied"
    assert parse_time(occupancy["latest_report_time"]) == (saved.submission_time)
    assert parse_time(occupancy["expires_at"]) == (
        saved.submission_time + timedelta(seconds=3600)
    )

    expected_remaining = (
        parse_time(occupancy["expires_at"]) - parse_time(body["server_time"])
    ).total_seconds()

    assert occupancy["remaining_seconds"] == pytest.approx(expected_remaining)


def test_int_10_missing_report(db_client):
    """Oracle: FR-01; API contract section 2."""

    response = db_client.get("/api/rooms/DEMO-A-101/occupancy")

    assert response.status_code == 200
    assert response.json()["occupancy"] == {
        "label": "Unknown",
        "latest_report_time": None,
        "expires_at": None,
        "remaining_seconds": 0,
    }


@pytest.mark.parametrize(
    "age, expected_label, expected_remaining",
    [
        (3599, "Reported Empty", 1),
        (3600, "Unknown", 0),
        (3601, "Unknown", 0),
    ],
)
def test_int_11_13_expiration_boundaries(
    db_client,
    seeded_pg_conn,
    fixed_now,
    monkeypatch,
    age,
    expected_label,
    expected_remaining,
):
    """Oracle: FR-01, FR-13, FR-14; ADR-03."""

    from roomradar import api

    controlled_now = fixed_now + timedelta(seconds=age)

    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            if tz is None:
                return controlled_now.replace(tzinfo=None)
            return controlled_now.astimezone(tz)

    monkeypatch.setattr(api, "datetime", FixedDateTime)

    RoomRepository(seeded_pg_conn).append_report(
        "DEMO-A-101",
        "Empty",
        submission_time_override=fixed_now,
    )

    response = db_client.get("/api/rooms/DEMO-A-101/occupancy")

    assert response.status_code == 200

    body = response.json()
    occupancy = body["occupancy"]

    assert parse_time(body["server_time"]) == controlled_now
    assert occupancy["label"] == expected_label
    assert occupancy["remaining_seconds"] == expected_remaining
    assert parse_time(occupancy["latest_report_time"]) == fixed_now
    assert parse_time(occupancy["expires_at"]) == (fixed_now + timedelta(seconds=3600))


def test_int_14_anonymous_reporting(db_client, seeded_pg_conn):
    """Oracle: FR-02; API contract sections 1 and 3."""

    response = db_client.post(
        "/api/rooms/DEMO-A-101/reports",
        json={
            "observation": "Empty",
            "username": "synthetic-test-user",
        },
    )

    assert_error(response, 422, "VALIDATION_ERROR")
    assert "synthetic-test-user" not in response.text
    assert report_count(seeded_pg_conn) == 0

    response = db_client.post(
        "/api/rooms/DEMO-A-101/reports",
        json={"observation": "Empty"},
    )

    assert response.status_code == 201
    assert set(response.json()["accepted_report"]) == {
        "observation",
        "submission_time",
        "acceptance_order",
    }
    assert report_count(seeded_pg_conn) == 1


def test_int_15_latest_accepted_report(db_client):
    """Oracle: FR-12; ADR-02."""

    first = db_client.post(
        "/api/rooms/DEMO-A-101/reports",
        json={"observation": "Empty"},
    )

    second = db_client.post(
        "/api/rooms/DEMO-A-101/reports",
        json={"observation": "Occupied"},
    )

    assert first.status_code == 201
    assert second.status_code == 201

    assert (
        second.json()["accepted_report"]["acceptance_order"]
        > (first.json()["accepted_report"]["acceptance_order"])
    )

    response = db_client.get("/api/rooms/DEMO-A-101/occupancy")

    assert response.status_code == 200
    assert response.json()["occupancy"]["label"] == ("Reported Occupied")


def test_int_16_room_details(db_client):
    """Oracle: FR-03; API contract sections 2 and 3."""

    response = db_client.get("/api/rooms/DEMO-A-101")

    assert response.status_code == 200

    room = response.json()["room"]

    assert room["room_identifier"] == "DEMO-A-101"
    assert room["building"] == "Demo Building A"
    assert room["capacity"] == 4
    assert room["amenities"] == ["Whiteboard"]
    assert room["occupancy"]["label"] == "Unknown"


@pytest.mark.parametrize("suffix", ["", "/occupancy"])
def test_int_17_unknown_room_details(db_client, suffix):
    """Oracle: API contract sections 3 and 4."""

    response = db_client.get(f"/api/rooms/INVALID-ROOM{suffix}")

    assert_error(response, 404, "ROOM_NOT_FOUND")


@pytest.mark.parametrize(
    "minimum, expected",
    [
        (
            1,
            [
                "DEMO-A-101",
                "DEMO-A-102",
                "DEMO-B-201",
                "DEMO-C-301",
            ],
        ),
        (
            4,
            [
                "DEMO-A-101",
                "DEMO-A-102",
                "DEMO-B-201",
                "DEMO-C-301",
            ],
        ),
        (
            5,
            [
                "DEMO-A-102",
                "DEMO-B-201",
                "DEMO-C-301",
            ],
        ),
        (11, []),
    ],
)
def test_int_19_capacity_boundaries(db_client, minimum, expected):
    """Oracle: FR-07; API contract section 3."""

    response = db_client.get(
        "/api/rooms",
        params={"minimum_capacity": minimum},
    )

    assert response.status_code == 200
    assert room_ids(response) == expected


@pytest.mark.parametrize("minimum", [0, -1, "invalid"])
def test_int_19_invalid_capacity(db_client, minimum):
    """Oracle: API contract sections 3 and 4."""

    response = db_client.get(
        "/api/rooms",
        params={"minimum_capacity": minimum},
    )

    assert_error(response, 422, "VALIDATION_ERROR")


@pytest.mark.parametrize(
    "amenity, expected",
    [
        (
            "Whiteboard",
            [
                "DEMO-A-101",
                "DEMO-A-102",
                "DEMO-C-301",
            ],
        ),
        ("Nonexistent Amenity", []),
    ],
)
def test_int_20_amenity_filter(db_client, amenity, expected):
    """Oracle: FR-08; API contract section 3."""

    response = db_client.get(
        "/api/rooms",
        params={"amenity": amenity},
    )

    assert response.status_code == 200
    assert room_ids(response) == expected


def test_committed_report_is_acknowledged_when_status_read_fails(
    db_client, seeded_pg_conn, monkeypatch
):
    """A failed status refresh must not hide a confirmed report commit."""
    original_get_latest = RoomRepository.get_latest_report

    def failing_status_read(self, room_identifier):
        raise psycopg.OperationalError("Synthetic post-commit read failure")

    with monkeypatch.context() as patch:
        patch.setattr(RoomRepository, "get_latest_report", failing_status_read)
        response = db_client.post(
            "/api/rooms/DEMO-A-101/reports",
            json={"observation": "Occupied"},
        )

    saved = original_get_latest(RoomRepository(seeded_pg_conn), "DEMO-A-101")

    # Verify that storage succeeded independently of the HTTP response.
    assert saved is not None
    assert saved.observation == "Occupied"
    assert report_count(seeded_pg_conn) == 1

    assert response.status_code == 201
    body = response.json()
    assert body["message"] == "Report accepted"
    assert body["occupancy"] is None
    assert body["accepted_report"]["acceptance_order"] == saved.acceptance_order
    assert parse_time(body["accepted_report"]["submission_time"]) == (
        saved.submission_time
    )
    assert "Synthetic post-commit read failure" not in response.text
