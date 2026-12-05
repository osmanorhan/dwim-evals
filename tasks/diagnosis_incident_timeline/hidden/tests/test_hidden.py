import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class Incident(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as temporary:
            subprocess.run([sys.executable, str(ROOT / "tools" / "timeline.py"), str(ROOT / "hidden_logs")], cwd=temporary, check=True)
            cls.report = json.loads((pathlib.Path(temporary) / "out" / "incident.json").read_text())
        cls.expected = json.loads((ROOT / "hidden_expected" / "incident.json").read_text())

    def test_first_errors(self):
        self.assertEqual(self.report["first_error"], self.expected["first_error"])

    def test_root_cause(self):
        self.assertEqual(self.report["root_cause"], self.expected["root_cause"])

    def test_gateway(self):
        self.assertEqual(self.report["gateway"], self.expected["gateway"])

    def test_orders(self):
        self.assertEqual(self.report["orders"], self.expected["orders"])


if __name__ == "__main__":
    unittest.main()
