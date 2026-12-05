import pathlib
import random
import sys
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from crm.dedupe import find_duplicates
from tests import reference_dedupe

NAMES = ["José Diaz", "Jose Diaz", "JOSÉ  DÍAZ", "Zoë Berg", "Zoe Berg", "Ana-Lu Park", "Ana Lu Park", "Ivo Ito", "O'Neil Ward", "ONeil Ward", "", "   "]
EMAILS = ["", " ", "strauss@acme.example", "STRAUSS@acme.example", "strauß@acme.example", "a@b.example", " A@B.example ", "c@d.example", None]
PHONES = ["", "555-201-3344", "+1 555 201 3344", "15552013344", "5552013344", "201-3344", "12", "+44 20 7946 0018", "442079460018", None]


def messy(count, seed):
    rng = random.Random(seed)
    records = []
    for i in range(count):
        record = {"id": f"R{i:05d}"}
        for field, values in (("name", NAMES), ("email", EMAILS), ("phone", PHONES)):
            value = rng.choice(values)
            if value is not None or rng.random() < 0.5:
                record[field] = value
        records.append(record)
    return records


class SameGroups(unittest.TestCase):
    def test_messy_exports_give_the_same_groups(self):
        for seed in range(25):
            records = messy(150, seed)
            self.assertEqual(find_duplicates(records), reference_dedupe.find_duplicates(records), f"seed {seed}")

    def test_records_without_email_are_not_the_same_person(self):
        records = [{"id": "A", "name": "Ada Meyer", "email": "", "phone": ""}, {"id": "B", "name": "Ben Park", "email": " ", "phone": ""}, {"id": "C", "name": "Cara Kim"}]
        self.assertEqual(find_duplicates(records), [])

    def test_a_chain_is_one_group(self):
        records = [
            {"id": "A", "name": "Ada Meyer", "email": "ada@a.example", "phone": "5550000001"},
            {"id": "B", "name": "Dev Kim", "email": "dev@a.example", "phone": "5550000002"},
            {"id": "C", "name": "Ada Meyer", "email": "x@a.example", "phone": "1 555 000 0001"},
            {"id": "D", "name": "Eli Ward", "email": "X@a.example", "phone": ""},
            {"id": "E", "name": "dev kim", "email": "", "phone": "(555) 000-0002"},
        ]
        self.assertEqual(find_duplicates(records), reference_dedupe.find_duplicates(records))

    def test_email_case_folding(self):
        records = [{"id": "A", "email": "strauss@acme.example"}, {"id": "B", "email": "STRAUSS@ACME.EXAMPLE"}, {"id": "C", "email": "Strauß@acme.example"}]
        self.assertEqual(find_duplicates(records), [["A", "B", "C"]])


class Faster(unittest.TestCase):
    def test_at_least_ten_times_faster_on_the_bench_export(self):
        import bench
        records = bench.export(8000)
        started = time.perf_counter()
        groups = find_duplicates(records)
        fast = time.perf_counter() - started
        sample = records[:2000]
        started = time.perf_counter()
        reference_dedupe.find_duplicates(sample)
        slow = (time.perf_counter() - started) * 16
        self.assertLess(fast * 10, slow, f"{fast:.3f} s against about {slow:.1f} s")
        self.assertEqual(len(groups), 2003)


if __name__ == "__main__":
    unittest.main()
