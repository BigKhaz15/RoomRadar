"""Shared fixtures for RoomRadar integration testing."""

from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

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
