import json
import math
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class Scipy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as temporary:
            work = pathlib.Path(temporary)
            shutil.copytree(ROOT / "analysis", work / "analysis")
            shutil.copytree(ROOT / "hidden_data", work / "data")
            subprocess.run([sys.executable, "-m", "analysis.correlate"], cwd=work, check=True)
            cls.report = json.loads((work / "out" / "correlations.json").read_text())
        cls.expected = json.loads((ROOT / "hidden_expected" / "correlations.json").read_text())

    def compare(self, field, small):
        self.assertEqual(len(self.report), len(self.expected))
        for got, want in zip(self.report, self.expected):
            if (want["n"] < 15) != small:
                continue
            key = (want["team"], want["x"], want["y"], field)
            if want[field] is None:
                self.assertIsNone(got[field], key)
            else:
                self.assertTrue(math.isclose(got[field], want[field], rel_tol=1e-6, abs_tol=1e-12), (key, got[field], want[field]))

    def test_rows(self):
        self.assertEqual([(e["team"], e["x"], e["y"], e["n"]) for e in self.report], [(e["team"], e["x"], e["y"], e["n"]) for e in self.expected])

    def test_coefficients(self):
        for small in (True, False):
            self.compare("pearson_r", small)
            self.compare("spearman_rho", small)

    def test_p_values_for_large_teams(self):
        self.compare("pearson_p", False)
        self.compare("spearman_p", False)

    def test_p_values_for_small_teams(self):
        self.compare("pearson_p", True)
        self.compare("spearman_p", True)


if __name__ == "__main__":
    unittest.main()
