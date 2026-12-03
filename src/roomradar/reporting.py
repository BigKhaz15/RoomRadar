"""Validation and storage coordination for anonymous occupancy reports."""

import psycopg

from roomradar.database import get_connection, get_database_url
from roomradar.errors import (
    InvalidObservationError,
    RoomNotFoundError,
    StorageUnavailableError,
)
from roomradar.repository import RoomRepository
from roomradar.schemas import ReportRecord


def _accept_report(
    repository: RoomRepository,
    room_identifier: str,
    observation: str,
) -> ReportRecord:
    if repository.get_room(room_identifier) is None:
        raise RoomNotFoundError()

    # append_report returns only after its transaction commits.
    return repository.append_report(room_identifier, observation)


def submit_report(
    room_identifier: str,
    observation: str,
    *,
    repository: RoomRepository | None = None,
) -> ReportRecord:
    if observation not in ("Empty", "Occupied"):
        raise InvalidObservationError()

    try:
        if repository is not None:
            return _accept_report(repository, room_identifier, observation)

        try:
            database_url = get_database_url()
        except RuntimeError as exc:
            raise StorageUnavailableError() from exc

        with get_connection(database_url) as conn:
            return _accept_report(RoomRepository(conn), room_identifier, observation)
    except psycopg.Error as exc:
        raise StorageUnavailableError() from exc
