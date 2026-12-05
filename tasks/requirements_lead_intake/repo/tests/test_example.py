import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class Example(unittest.TestCase):
    def test_a_batch_goes_through(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = pathlib.Path(temporary)
            shutil.copytree(ROOT / "intake", work / "intake")
            shutil.copytree(ROOT / "data", work / "data")
            subprocess.run([sys.executable, "-m", "intake", "submit", "data/lead_input.json"], cwd=work, check=True)
            summary = json.loads((work / "out" / "submission.json").read_text())
            self.assertEqual(summary["batchId"], "B-2025-12-02-0931")
            self.assertEqual(summary["total"], 47)
            crm = json.loads((work / "data" / "crm_leads.json").read_text())
            self.assertGreater(len(crm), 420)


if __name__ == "__main__":
    unittest.main()
