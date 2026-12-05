import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class Cleaning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        work = pathlib.Path(cls.temporary.name)
        shutil.copytree(ROOT / "intake", work / "intake")
        shutil.copytree(ROOT / "data", work / "data")
        subprocess.run([sys.executable, "-m", "intake", "submit", "data/lead_input.json"], cwd=work, check=True, capture_output=True)
        cls.crm = {record["email"]: record for record in json.loads((work / "data" / "crm_leads.json").read_text())}

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def test_emails_are_lowercased(self):
        self.assertIn("oz.meyer183@gmail.example", self.crm)

    def test_international_phone_keeps_its_country_code(self):
        phones = [record["phone"] for record in self.crm.values() if record["phone"].startswith("+44")]
        self.assertTrue(phones)

    def test_phone_without_country_code_gets_plus_one(self):
        self.assertEqual(self.crm["oz.meyer183@gmail.example"]["phone"], "+16598647035")


if __name__ == "__main__":
    unittest.main()
