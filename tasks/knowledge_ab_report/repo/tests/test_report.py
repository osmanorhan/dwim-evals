import csv
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class Report(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        work = pathlib.Path(cls.temporary.name)
        shutil.copytree(ROOT / "analysis", work / "analysis")
        shutil.copytree(ROOT / "data", work / "data")
        subprocess.run([sys.executable, "-m", "analysis.report"], cwd=work, check=True)
        cls.text = (work / "out" / "report.json").read_text()
        cls.report = json.loads(cls.text)
        with open(ROOT / "data" / "exposures.csv", newline="") as f:
            cls.exposed = {row["user_id"] for row in csv.DictReader(f)}

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def test_every_exposed_user_is_counted_once(self):
        population = self.report["population"]
        self.assertEqual(population["control"] + population["treatment"] + sum(population["excluded"].values()), len(self.exposed))
        self.assertEqual(set(population["excluded"]), {"internal", "bots", "both_variants"})

    def test_metrics_in_order(self):
        self.assertEqual([m["metric"] for m in self.report["metrics"]], ["signup", "checkout", "purchase", "refund", "support_ticket", "upgrade", "share", "invite"])

    def test_rates_and_adjusted_values(self):
        for m in self.report["metrics"]:
            self.assertTrue(0 <= m["control_rate"] <= 1 and 0 <= m["treatment_rate"] <= 1)
            self.assertAlmostEqual(m["lift"], m["treatment_rate"] - m["control_rate"], places=5)
            self.assertGreaterEqual(m["q_value"], m["p_value"])
            self.assertEqual(m["significant"], m["q_value"] < 0.05)

    def test_written_sorted_and_indented(self):
        self.assertEqual(self.text, json.dumps(self.report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    unittest.main()
