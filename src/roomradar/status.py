"""Derive a room's displayed occupancy from its latest report."""

from datetime import datetime, timedelta

from roomradar.schemas import OccupancyState, ReportRecord

REPORT_LIFETIME = timedelta(minutes=60)

LABELS = {
    "Empty": "Reported Empty",
    "Occupied": "Reported Occupied",
}


def derive_status(report: ReportRecord | None, now: datetime) -> OccupancyState:
    # Case 1: the room has never been reported.
    if report is None:
        return OccupancyState(
            label="Unknown",
            latest_report_time=None,
            expires_at=None,
            remaining_seconds=0,
        )

    expires_at = report.submission_time + REPORT_LIFETIME

    # Case 2: the report is too old. Keep the times so the page can show them.
    if now >= expires_at:
        return OccupancyState(
            label="Unknown",
            latest_report_time=report.submission_time,
            expires_at=expires_at,
            remaining_seconds=0,
        )

    # Case 3: the report is still active.
    return OccupancyState(
        label=LABELS[report.observation],
        latest_report_time=report.submission_time,
        expires_at=expires_at,
        remaining_seconds=(expires_at - now).total_seconds(),
    )