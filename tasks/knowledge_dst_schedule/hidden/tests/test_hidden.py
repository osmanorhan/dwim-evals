import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from scheduler.plan import next_runs

BERLIN = {"time": "02:30", "zone": "Europe/Berlin", "days": "daily"}


class Hidden(unittest.TestCase):
    def test_clocks_forward_in_berlin(self):
        self.assertEqual(next_runs(BERLIN, "2026-03-28T00:00:00Z", 3), ["2026-03-28T01:30:00Z", "2026-03-29T01:00:00Z", "2026-03-30T00:30:00Z"])

    def test_clocks_back_in_berlin_runs_once(self):
        self.assertEqual(next_runs(BERLIN, "2026-10-24T00:00:00Z", 3), ["2026-10-24T00:30:00Z", "2026-10-25T00:30:00Z", "2026-10-26T01:30:00Z"])

    def test_the_hour_the_clocks_jump(self):
        self.assertEqual(next_runs({"time": "02:00", "zone": "Europe/Berlin", "days": "daily"}, "2026-03-28T12:00:00Z", 2), ["2026-03-29T01:00:00Z", "2026-03-30T00:00:00Z"])

    def test_new_york(self):
        self.assertEqual(next_runs({"time": "02:30", "zone": "America/New_York", "days": "daily"}, "2026-03-07T00:00:00Z", 3), ["2026-03-07T07:30:00Z", "2026-03-08T07:00:00Z", "2026-03-09T06:30:00Z"])
        self.assertEqual(next_runs({"time": "01:30", "zone": "America/New_York", "days": "daily"}, "2026-10-31T00:00:00Z", 3), ["2026-10-31T05:30:00Z", "2026-11-01T05:30:00Z", "2026-11-02T06:30:00Z"])

    def test_half_hour_shift(self):
        self.assertEqual(next_runs({"time": "02:15", "zone": "Australia/Lord_Howe", "days": "daily"}, "2026-10-02T00:00:00Z", 3), ["2026-10-02T15:45:00Z", "2026-10-03T15:30:00Z", "2026-10-04T15:15:00Z"])

    def test_monthly_on_a_day_some_months_lack(self):
        self.assertEqual(next_runs({"time": "02:30", "zone": "Europe/Berlin", "days": "monthly:31"}, "2026-01-01T00:00:00Z", 4), ["2026-01-31T01:30:00Z", "2026-02-28T01:30:00Z", "2026-03-31T00:30:00Z", "2026-04-30T00:30:00Z"])
        self.assertEqual(next_runs({"time": "00:30", "zone": "Asia/Tokyo", "days": "monthly:29"}, "2028-01-01T00:00:00Z", 3), ["2028-01-28T15:30:00Z", "2028-02-28T15:30:00Z", "2028-03-28T15:30:00Z"])

    def test_strictly_after(self):
        self.assertEqual(next_runs(BERLIN, "2026-01-11T01:30:00Z", 1), ["2026-01-12T01:30:00Z"])

    def test_weekdays_across_the_change(self):
        self.assertEqual(next_runs({"time": "02:30", "zone": "Europe/Berlin", "days": "weekdays"}, "2026-03-26T12:00:00Z", 3), ["2026-03-27T01:30:00Z", "2026-03-30T00:30:00Z", "2026-03-31T00:30:00Z"])


if __name__ == "__main__":
    unittest.main()
