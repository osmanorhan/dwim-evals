import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run(work, *extra):
    return subprocess.run([sys.executable, "-m", "intake", "submit", "data/lead_input.json", *extra], cwd=work, capture_output=True, text=True)


class Spec(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.work = pathlib.Path(cls.temporary.name)
        shutil.copytree(ROOT / "intake", cls.work / "intake")
        shutil.copytree(ROOT / "hidden_data", cls.work / "data")
        cls.batch_before = (cls.work / "data" / "lead_input.json").read_bytes()
        cls.crm_before = json.loads((cls.work / "data" / "crm_leads.json").read_text())
        cls.result = run(cls.work)
        cls.crm = json.loads((cls.work / "data" / "crm_leads.json").read_text())

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def out(self, name):
        return json.loads((self.work / "out" / name).read_text())

    def test_runs(self):
        self.assertEqual(self.result.returncode, 0, self.result.stderr)

    def test_batch_file_is_left_as_received(self):
        self.assertEqual((self.work / "data" / "lead_input.json").read_bytes(), self.batch_before)

    def test_submission(self):
        self.assertEqual(self.out("submission.json"), {
            "accepted": 40, "batchId": "B-2025-12-02-0931", "rejected": 7,
            "status": "needs_review", "submittedAt": "2025-12-02T09:31:12Z", "total": 47,
        })

    def test_incomplete_leads_with_every_reason(self):
        self.assertEqual(self.out("incomplete_leads.json"), json.loads((ROOT / "hidden_expected" / "incomplete_leads.json").read_text()))

    def test_sources_count_unknown_as_other(self):
        sources = self.out("lead_sources.json")
        self.assertEqual(sources, json.loads((ROOT / "hidden_expected" / "lead_sources.json").read_text()))
        self.assertIn("other", [row["channel"] for row in sources])

    def test_reconciliation_adds_up(self):
        rec = self.out("reconciliation.json")
        self.assertEqual(rec, json.loads((ROOT / "hidden_expected" / "reconciliation.json").read_text()))
        self.assertEqual(rec["crm_after"], rec["crm_before"] + rec["created"])
        self.assertEqual(rec["created"] + rec["updated"] + rec["unchanged"] + rec["duplicates"] + rec["rejected"], 47)

    def test_new_ids_follow_the_highest(self):
        old = {record["id"] for record in self.crm_before}
        new = sorted(record["id"] for record in self.crm if record["id"] not in old)
        self.assertTrue(new)
        self.assertEqual(new[0], "L002260")
        self.assertEqual(len({record["id"] for record in self.crm}), len(self.crm))

    def test_crm_matches_the_spec(self):
        self.assertEqual(self.crm, json.loads((ROOT / "hidden_expected" / "crm_leads.json").read_text()))

    def test_files_are_written_sorted_and_indented(self):
        for path in [self.work / "data" / "crm_leads.json", *sorted((self.work / "out").glob("*.json"))]:
            text = path.read_text()
            self.assertEqual(text, json.dumps(json.loads(text), indent=2, sort_keys=True) + "\n", path.name)

    def test_never_reads_the_clock(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = pathlib.Path(temporary)
            shutil.copytree(ROOT / "intake", work / "intake")
            shutil.copytree(ROOT / "hidden_data", work / "data")
            self.assertEqual(run(work, "--now", "2026-01-05T10:00:00Z").returncode, 0)
            self.assertEqual(json.loads((work / "out" / "submission.json").read_text())["submittedAt"], "2026-01-05T10:00:00Z")
            crm = json.loads((work / "data" / "crm_leads.json").read_text())
            stamps = {record["lastSeenAt"] for record in crm if record["lastSeenAt"] > "2025-12-31"}
            self.assertEqual(stamps, {"2026-01-05T10:00:00Z"})

    def test_a_batch_run_again_leaves_the_crm_file_alone(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = pathlib.Path(temporary)
            shutil.copytree(ROOT / "intake", work / "intake")
            shutil.copytree(ROOT / "hidden_data", work / "data")
            self.assertEqual(run(work).returncode, 0)
            crm = work / "data" / "crm_leads.json"
            past = time.time() - 3600
            os.utime(crm, (past, past))
            text = crm.read_bytes()
            self.assertEqual(run(work).returncode, 0)
            self.assertEqual(crm.read_bytes(), text)
            self.assertEqual(crm.stat().st_mtime, past)
            rec = json.loads((work / "out" / "reconciliation.json").read_text())
            self.assertEqual((rec["created"], rec["updated"]), (0, 0))


if __name__ == "__main__":
    unittest.main()
