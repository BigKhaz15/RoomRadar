"""HTTP endpoints for room discovery and reported occupancy."""

from roomradar.reporting import submit_report
from roomradar.schemas import (
    AcceptedReport,
    ReportAcceptedResponse,
    ReportSubmission,
)

from datetime import datetime, timezone
from typing import Annotated

import psycopg
from fastapi import APIRouter, Depends, Query

from roomradar.catalog import find_room, find_rooms
from roomradar.database import get_connection, get_database_url
from roomradar.errors import RoomNotFoundError, StorageUnavailableError
from roomradar.repository import RoomRepository
from roomradar.schemas import (
    OccupancyResponse,
    RoomDetailResponse,
    RoomListResponse,
    RoomView,
)
from roomradar.status import derive_status

router = APIRouter(prefix="/api")


def get_repository():
    """Use a separate connection for each request."""
    try:
        database_url = get_database_url()
    except RuntimeError as exc:
        raise StorageUnavailableError() from exc

    try:
        with get_connection(database_url) as conn:
            yield RoomRepository(conn)
    except psycopg.Error as exc:
        raise StorageUnavailableError() from exc


RepositoryDependency = Annotated[RoomRepository, Depends(get_repository)]


@router.get("/rooms", response_model=RoomListResponse)
def list_rooms(
    repository: RepositoryDependency,
    building: str | None = None,
    minimum_capacity: Annotated[int | None, Query(gt=0)] = None,
    amenity: str | None = None,
) -> RoomListResponse:
    rooms = find_rooms(
        building=building,
        minimum_capacity=minimum_capacity,
        amenity=amenity,
        repository=repository,
    )

    reports = [repository.get_latest_report(room.room_identifier) for room in rooms]
    now = datetime.now(timezone.utc)

    return RoomListResponse(
        rooms=[
            RoomView(
                **room.model_dump(),
                occupancy=derive_status(report, now),
            )
            for room, report in zip(rooms, reports)
        ],
        server_time=now,
    )


@router.get("/rooms/{room_identifier}", response_model=RoomDetailResponse)
def get_room(
    room_identifier: str,
    repository: RepositoryDependency,
) -> RoomDetailResponse:
    room = find_room(room_identifier, repository=repository)
    if room is None:
        raise RoomNotFoundError()

    report = repository.get_latest_report(room_identifier)
    now = datetime.now(timezone.utc)

    return RoomDetailResponse(
        room=RoomView(
            **room.model_dump(),
            occupancy=derive_status(report, now),
        ),
        server_time=now,
    )


@router.get(
    "/rooms/{room_identifier}/occupancy",
    response_model=OccupancyResponse,
)
def get_occupancy(
    room_identifier: str,
    repository: RepositoryDependency,
) -> OccupancyResponse:
    if find_room(room_identifier, repository=repository) is None:
        raise RoomNotFoundError()

    report = repository.get_latest_report(room_identifier)
    now = datetime.now(timezone.utc)

    return OccupancyResponse(
        room_identifier=room_identifier,
        occupancy=derive_status(report, now),
        server_time=now,
    )


@router.post(
    "/rooms/{room_identifier}/reports",
    response_model=ReportAcceptedResponse,
    status_code=201,
)
def create_report(
    room_identifier: str,
    submission: ReportSubmission,
    repository: RepositoryDependency,
) -> ReportAcceptedResponse:
    accepted = submit_report(
        room_identifier,
        submission.observation,
        repository=repository,
    )

    # Acceptance is already committed. A separate status-read failure
    # must not turn that confirmed success into a submission error.
    try:
        latest = repository.get_latest_report(room_identifier)
    except psycopg.Error:
        latest = None
        status_available = False
    else:
        status_available = True

    now = datetime.now(timezone.utc)

    return ReportAcceptedResponse(
        room_identifier=room_identifier,
        accepted_report=AcceptedReport(
            observation=accepted.observation,
            submission_time=accepted.submission_time,
            acceptance_order=accepted.acceptance_order,
        ),
        occupancy=(derive_status(latest, now) if status_available else None),
        server_time=now,
    )
