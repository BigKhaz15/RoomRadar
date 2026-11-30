"""Occupancy status derivation checks.

Oracles: docs/p3/api-contract.md section 2 (room representation)
and section 7 (acceptance and expiration rules).
"""

import unittest
from datetime import datetime, timedelta, timezone

from roomradar.schemas import ReportRecord
from roomradar.status import derive_status

SUBMITTED = datetime(2026, 11, 23, 18, 0, tzinfo=timezone.utc)
EXPIRES = SUBMITTED + timedelta(minutes=60)


def make_report(observation="Empty"):
    return ReportRecord(
        room_identifier="DEMO-A-101",
        observation=observation,
        submission_time=SUBMITTED,
        acceptance_order=1,
    )


class DeriveStatusTests(unittest.TestCase):
    def test_missing_report_is_unknown(self):
        state = derive_status(None, SUBMITTED)
        self.assertEqual(state.label, "Unknown")
        self.assertIsNone(state.latest_report_time)
        self.assertIsNone(state.expires_at)
        self.assertEqual(state.remaining_seconds, 0)

    def test_active_report_shows_observation_label(self):
        cases = [
            ("Empty", "Reported Empty"),
            ("Occupied", "Reported Occupied"),
        ]
        for observation, label in cases:
            with self.subTest(observation=observation):
                state = derive_status(
                    make_report(observation), SUBMITTED + timedelta(minutes=40)
                )
                self.assertEqual(state.label, label)
                self.assertEqual(state.latest_report_time, SUBMITTED)
                self.assertEqual(state.expires_at, EXPIRES)
                self.assertEqual(state.remaining_seconds, 1200)

    def test_fresh_report_has_full_lifetime(self):
        state = derive_status(make_report(), SUBMITTED)
        self.assertEqual(state.remaining_seconds, 3600)

    def test_one_second_before_expiry_is_still_active(self):
        state = derive_status(make_report(), EXPIRES - timedelta(seconds=1))
        self.assertEqual(state.label, "Reported Empty")
        self.assertEqual(state.remaining_seconds, 1)

    def test_remaining_seconds_are_not_rounded(self):
        state = derive_status(
            make_report(), EXPIRES - timedelta(seconds=30, milliseconds=500)
        )
        self.assertEqual(state.remaining_seconds, 30.5)

    def test_expired_report_is_unknown_and_keeps_timestamps(self):
        cases = [
            ("exactly at expiry", EXPIRES),
            ("after expiry", EXPIRES + timedelta(hours=2)),
        ]
        for name, now in cases:
            with self.subTest(case=name):
                state = derive_status(make_report("Occupied"), now)
                self.assertEqual(state.label, "Unknown")
                self.assertEqual(state.latest_report_time, SUBMITTED)
                self.assertEqual(state.expires_at, EXPIRES)
                self.assertEqual(state.remaining_seconds, 0)


if __name__ == "__main__":
    unittest.main()