import csv
import json
import math
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXPECTED = ROOT / "hidden_expected"


def generate(mission):
    temporary = tempfile.TemporaryDirectory()
    work = pathlib.Path(temporary.name)
    shutil.copytree(ROOT / "orbit", work / "orbit")
    shutil.copy(mission, work / "mission.json")
    result = subprocess.run([sys.executable, "-m", "orbit", "propagate", "mission.json"], cwd=work, capture_output=True, text=True, timeout=600)
    return temporary, work, result


def rows(path):
    with open(path) as f:
        return list(csv.reader(f))


class Ephemeris(unittest.TestCase):
    mission = EXPECTED / "mission.json"
    reference = EXPECTED

    @classmethod
    def setUpClass(cls):
        cls.temporary, cls.work, cls.result = generate(cls.mission)

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def test_runs(self):
        self.assertEqual(self.result.returncode, 0, self.result.stderr)

    def test_samples_at_every_step_both_ends_included(self):
        got = rows(self.work / "out" / "ephemeris.csv")
        want = rows(self.reference / "ephemeris.csv")
        self.assertEqual(got[0], want[0])
        self.assertEqual([row[0] for row in got[1:]], [row[0] for row in want[1:]])

    def test_positions_within_fifty_metres(self):
        got = rows(self.work / "out" / "ephemeris.csv")[1:]
        want = rows(self.reference / "ephemeris.csv")[1:]
        self.assertEqual(len(got), len(want))
        worst = max(
            (math.dist([float(c) for c in a[1:4]], [float(c) for c in b[1:4]]) * 1000, b[0])
            for a, b in zip(got, want)
        )
        self.assertLess(worst[0], 50, f"{worst[0]:.0f} m off at t={worst[1]} s")

    def test_written_to_the_stated_precision(self):
        for row in rows(self.work / "out" / "ephemeris.csv")[1:]:
            self.assertRegex(row[0], r"^\d+$")
            for cell in row[1:4]:
                self.assertRegex(cell, r"^-?\d+\.\d{6}$")
            for cell in row[4:]:
                self.assertRegex(cell, r"^-?\d+\.\d{9}$")

    def test_summary(self):
        got = json.loads((self.work / "out" / "summary.json").read_text())
        want = json.loads((self.reference / "summary.json").read_text())
        self.assertEqual(got["satellite"], want["satellite"])
        self.assertEqual(got["samples"], want["samples"])
        self.assertAlmostEqual(got["final_sma_km"], want["final_sma_km"], delta=0.010)
        self.assertAlmostEqual(got["min_altitude_km"], want["min_altitude_km"], delta=0.050)
        self.assertAlmostEqual(got["max_altitude_km"], want["max_altitude_km"], delta=0.050)


class SecondMission(Ephemeris):
    mission = EXPECTED / "mission2.json"
    reference = EXPECTED / "second"


if __name__ == "__main__":
    unittest.main()
