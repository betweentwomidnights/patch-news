from datetime import date, datetime, timezone
import unittest

from scripts.collect import edition_for, edition_start


class EditionTest(unittest.TestCase):
    def test_first_edition_bridges_midnight_and_four(self):
        cases = (
            (date(2026, 11, 30), datetime(2026, 11, 30, 7, tzinfo=timezone.utc)),
            (date(2026, 12, 1), datetime(2026, 12, 1, 7, tzinfo=timezone.utc)),
            (date(2026, 12, 2), datetime(2026, 12, 2, 11, tzinfo=timezone.utc)),
            (date(2026, 12, 3), datetime(2026, 12, 3, 11, tzinfo=timezone.utc)),
        )
        for day, expected in cases:
            with self.subTest(day=day):
                self.assertEqual(edition_start(day).astimezone(timezone.utc), expected)

    def test_activity_uses_the_boundary_at_four_sharp(self):
        cases = (
            (datetime(2026, 12, 1, 6, 59, 59, tzinfo=timezone.utc), date(2026, 11, 30)),
            (datetime(2026, 12, 1, 7, tzinfo=timezone.utc), date(2026, 12, 1)),
            (datetime(2026, 12, 2, 9, 40, 37, tzinfo=timezone.utc), date(2026, 12, 1)),
            (datetime(2026, 12, 2, 10, 59, 59, tzinfo=timezone.utc), date(2026, 12, 1)),
            (datetime(2026, 12, 2, 11, tzinfo=timezone.utc), date(2026, 12, 2)),
            (datetime(2026, 12, 3, 10, 59, 59, tzinfo=timezone.utc), date(2026, 12, 2)),
            (datetime(2026, 12, 3, 11, tzinfo=timezone.utc), date(2026, 12, 3)),
        )
        for stamp, expected in cases:
            with self.subTest(stamp=stamp):
                self.assertEqual(edition_for(stamp), expected)
