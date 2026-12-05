import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
STAMP = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$")


class Timeline(unittest.TestCase):
    def test_report_shape(self):
        with tempfile.TemporaryDirectory() as temporary:
            subprocess.run([sys.executable, str(ROOT / "tools" / "timeline.py"), str(ROOT / "logs")], cwd=temporary, check=True)
            text = (pathlib.Path(temporary) / "out" / "incident.json").read_text()
        report = json.loads(text)
        self.assertEqual(text, json.dumps(report, indent=2, sort_keys=True) + "\n")
        self.assertEqual(set(report["first_error"]), {"gateway", "orders", "payments", "db-proxy"})
        for value in list(report["first_error"].values()) + [report["gateway"]["first_5xx"], report["gateway"]["last_5xx"]]:
            self.assertRegex(value, STAMP)
        self.assertIn(report["root_cause"], report["first_error"])
        self.assertEqual(report["orders"]["lost"], sorted(report["orders"]["lost"]))
        self.assertEqual(report["orders"]["failed"], report["orders"]["recovered"] + len(report["orders"]["lost"]))


if __name__ == "__main__":
    unittest.main()
