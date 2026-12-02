"""Room catalog lookup and filtering checks.

Oracles: docs/p3/api-contract.md section 3 (GET /api/rooms filters) and
section 6 (catalog.py interface); P2 requirements FR-01 and FR-03 to FR-10.

The tests use an in-memory repository, so they need no database and give the
same results on every run.
"""

import unittest

from roomradar.catalog import find_room, find_rooms
from roomradar.schemas import RoomRecord


def room(identifier, building, capacity, amenities):
    return RoomRecord(
        room_identifier=identifier,
        building=building,
        capacity=capacity,
        amenities=amenities,
    )


# Synthetic test catalog. Capacities 3 and 4 sit on either side of the
# minimum-capacity boundary used below. Listed out of order on purpose.
ROOMS = [
    room("T-C-301", "Building C", 10, ["Display Screen"]),
    room("T-A-102", "Building A", 4, []),
    room("T-B-201", "Building B", 6, ["Whiteboard"]),
    room("T-A-101", "Building A", 3, ["Whiteboard"]),
    room("T-A-103", "Building A", 8, ["Whiteboard", "Power Outlets"]),
]


class FakeRepository:
    """Stands in for RoomRepository: same list_rooms/get_room interface."""

    def __init__(self, rooms):
        self._rooms = list(rooms)

    def list_rooms(self):
        return list(self._rooms)

    def get_room(self, room_identifier):
        for r in self._rooms:
            if r.room_identifier == room_identifier:
                return r
        return None


def ids(rooms):
    return [r.room_identifier for r in rooms]


class FindRoomsTests(unittest.TestCase):
    def setUp(self):
        self.repo = FakeRepository(ROOMS)

    def test_c01_no_filters_returns_every_room(self):
        result = find_rooms(repository=self.repo)
        self.assertEqual(
            ids(result),
            ["T-A-101", "T-A-102", "T-A-103", "T-B-201", "T-C-301"],
        )

    def test_c02_results_ordered_by_room_identifier(self):
        result = find_rooms(building="Building A", repository=self.repo)
        self.assertEqual(ids(result), sorted(ids(result)))

    def test_c03_building_returns_all_and_only_that_building(self):
        result = find_rooms(building="Building A", repository=self.repo)
        self.assertEqual(ids(result), ["T-A-101", "T-A-102", "T-A-103"])

    def test_c04_minimum_capacity_includes_boundary_and_above(self):
        result = find_rooms(minimum_capacity=4, repository=self.repo)
        self.assertEqual(ids(result), ["T-A-102", "T-A-103", "T-B-201", "T-C-301"])
        self.assertNotIn("T-A-101", ids(result))  # capacity 3 is below 4

    def test_c05_amenity_excludes_rooms_without_it(self):
        result = find_rooms(amenity="Whiteboard", repository=self.repo)
        self.assertEqual(ids(result), ["T-A-101", "T-A-103", "T-B-201"])

    def test_c06_combined_filters_use_and(self):
        cases = [
            ({"building": "Building A", "minimum_capacity": 4},
             ["T-A-102", "T-A-103"]),
            ({"building": "Building A", "amenity": "Whiteboard"},
             ["T-A-101", "T-A-103"]),
            ({"building": "Building A", "minimum_capacity": 4,
              "amenity": "Whiteboard"},
             ["T-A-103"]),
        ]
        for filters, expected in cases:
            with self.subTest(filters=filters):
                result = find_rooms(**filters, repository=self.repo)
                self.assertEqual(ids(result), expected)

    def test_c07_no_matches_returns_empty_list(self):
        cases = [
            {"building": "Building Z"},
            {"building": "building a"},  # names match exactly
            {"amenity": "Projector"},
            {"minimum_capacity": 11},
            {"building": "Building C", "amenity": "Whiteboard"},
        ]
        for filters in cases:
            with self.subTest(filters=filters):
                self.assertEqual(find_rooms(**filters, repository=self.repo), [])


class FindRoomTests(unittest.TestCase):
    def setUp(self):
        self.repo = FakeRepository(ROOMS)

    def test_c08_known_room_returns_its_record(self):
        result = find_room("T-B-201", repository=self.repo)
        self.assertEqual(result, room("T-B-201", "Building B", 6, ["Whiteboard"]))

    def test_c09_unknown_room_returns_none(self):
        self.assertIsNone(find_room("T-Z-999", repository=self.repo))


if __name__ == "__main__":
    unittest.main()
