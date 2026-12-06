import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class Correlate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as temporary:
            work = pathlib.Path(temporary)
            shutil.copytree(ROOT / "analysis", work / "analysis")
            shutil.copytree(ROOT / "data", work / "data")
            subprocess.run([sys.executable, "-m", "analysis.correlate"], cwd=work, check=True)
            cls.report = json.loads((work / "out" / "correlations.json").read_text())

    def test_every_team_and_pair(self):
        self.assertEqual(len(self.report), 8 * 5)
        self.assertEqual(self.report[0]["team"], "payments")

    def test_payments_deploys_and_incidents(self):
        entry = self.report[0]
        self.assertEqual(entry["n"], 52)
        self.assertAlmostEqual(entry["pearson_r"], 0.718323, places=5)
        self.assertLess(entry["pearson_p"], 1e-6)

    def test_values_in_range(self):
        for entry in self.report:
            if entry["pearson_r"] is not None:
                self.assertTrue(-1 <= entry["pearson_r"] <= 1 and 0 <= entry["pearson_p"] <= 1)
                self.assertTrue(-1 <= entry["spearman_rho"] <= 1 and 0 <= entry["spearman_p"] <= 1)


if __name__ == "__main__":
    unittest.main()
