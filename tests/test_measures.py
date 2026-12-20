import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from measures import (
    calculate_volume,
    calculate_median_time_to_close,
    calculate_p90_time_to_close,
    calculate_open_backlog,
    calculate_share_closed_within_allowed_time,
)


SAMPLE_ROWS = [
    {
        "COMP_NO": "C1",
        "COMP_TYPE": "LEAKAGE",
        "status": "CLOSED",
        "resolution_hours": 2,
        "time_allowed_hours": 4,
        "registration_datetime": "2026-12-01T09:00:00",
        "resolution_datetime": "2026-12-01T11:00:00",
    },
    {
        "COMP_NO": "C2",
        "COMP_TYPE": "NO WATER",
        "status": "CLOSED",
        "resolution_hours": 4,
        "time_allowed_hours": 4,
        "registration_datetime": "2026-12-01T09:00:00",
        "resolution_datetime": "2026-12-01T13:00:00",
    },
    {
        "COMP_NO": "C3",
        "COMP_TYPE": "LOW PRESSURE",
        "status": "RESOLVED",
        "resolution_hours": 6,
        "time_allowed_hours": 8,
        "registration_datetime": "2026-12-01T09:00:00",
        "resolution_datetime": "2026-12-01T15:00:00",
    },
    {
        "COMP_NO": "C4",
        "COMP_TYPE": "SEWER OVERFLOW",
        "status": "CLOSED",
        "resolution_hours": 8,
        "time_allowed_hours": 6,
        "registration_datetime": "2026-12-01T09:00:00",
        "resolution_datetime": "2026-12-01T17:00:00",
    },
    {
        "COMP_NO": "C5",
        "COMP_TYPE": "LEAKAGE",
        "status": "OPEN",
        "resolution_hours": None,
        "time_allowed_hours": 4,
        "registration_datetime": "2026-12-01T09:00:00",
        "resolution_datetime": None,
    },
    {
        "COMP_NO": "C6",
        "COMP_TYPE": "TEST",
        "status": "CLOSED",
        "resolution_hours": 1,
        "time_allowed_hours": 4,
        "registration_datetime": "2026-12-01T09:00:00",
        "resolution_datetime": "2026-12-01T10:00:00",
    },
    {
        "COMP_NO": "C7",
        "COMP_TYPE": "BILLING",
        "status": "CLOSED",
        "resolution_hours": 1,
        "time_allowed_hours": 4,
        "registration_datetime": "2026-12-01T09:00:00",
        "resolution_datetime": "2026-12-01T10:00:00",
    },
]


class TestMeasures(unittest.TestCase):

    def test_volume(self):
        self.assertEqual(calculate_volume(SAMPLE_ROWS), 5)

    def test_median_time_to_close(self):
        self.assertEqual(
            calculate_median_time_to_close(SAMPLE_ROWS), 5
        )

    def test_p90_time_to_close(self):
        self.assertAlmostEqual(
            calculate_p90_time_to_close(SAMPLE_ROWS), 7.4
        )

    def test_open_backlog(self):
        self.assertEqual(
            calculate_open_backlog(
                SAMPLE_ROWS, "2026-12-02T00:00:00"
            ),
            1,
        )

    def test_share_closed_within_allowed_time(self):
        self.assertEqual(
            calculate_share_closed_within_allowed_time(SAMPLE_ROWS),
            75.0,
        )


if __name__ == "__main__":
    unittest.main()
