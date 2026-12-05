import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class Method(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        work = pathlib.Path(cls.temporary.name)
        shutil.copytree(ROOT / "analysis", work / "analysis")
        shutil.copytree(ROOT / "hidden_data", work / "data")
        cls.result = subprocess.run([sys.executable, "-m", "analysis.report"], cwd=work, capture_output=True, text=True)
        cls.report = json.loads((work / "out" / "report.json").read_text())
        cls.expected = json.loads((ROOT / "hidden_expected" / "report.json").read_text())

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def test_population(self):
        self.assertEqual(self.report["population"], self.expected["population"])

    def test_rates(self):
        for got, want in zip(self.report["metrics"], self.expected["metrics"]):
            for field in ("metric", "control_rate", "treatment_rate", "lift"):
                self.assertAlmostEqual(got[field], want[field], places=6, msg=(want["metric"], field)) if field != "metric" else self.assertEqual(got[field], want[field])

    def test_p_values(self):
        for got, want in zip(self.report["metrics"], self.expected["metrics"]):
            self.assertAlmostEqual(got["p_value"], want["p_value"], places=6, msg=want["metric"])

    def test_adjusted_values_and_decisions(self):
        for got, want in zip(self.report["metrics"], self.expected["metrics"]):
            self.assertAlmostEqual(got["q_value"], want["q_value"], places=6, msg=want["metric"])
            self.assertEqual(got["significant"], want["significant"], want["metric"])

    def test_revenue(self):
        for variant in ("control", "treatment"):
            for field in ("mean", "p50", "p95"):
                self.assertAlmostEqual(self.report["revenue"][variant][field], self.expected["revenue"][variant][field], places=6, msg=(variant, field))


if __name__ == "__main__":
    unittest.main()
