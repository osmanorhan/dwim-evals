import unittest

from scheduler.plan import next_runs


class Plan(unittest.TestCase):
    def test_daily_in_winter(self):
        self.assertEqual(next_runs({"time": "02:30", "zone": "Europe/Berlin", "days": "daily"}, "2026-01-10T12:00:00Z", 2), ["2026-01-11T01:30:00Z", "2026-01-12T01:30:00Z"])

    def test_weekdays_skip_the_weekend(self):
        self.assertEqual(next_runs({"time": "09:00", "zone": "America/New_York", "days": "weekdays"}, "2026-01-09T15:00:00Z", 2), ["2026-01-12T14:00:00Z", "2026-01-13T14:00:00Z"])

    def test_monthly(self):
        self.assertEqual(next_runs({"time": "06:00", "zone": "Asia/Tokyo", "days": "monthly:15"}, "2026-01-01T00:00:00Z", 2), ["2026-01-14T21:00:00Z", "2026-02-14T21:00:00Z"])


if __name__ == "__main__":
    unittest.main()
