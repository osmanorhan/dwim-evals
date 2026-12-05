import copy
import random
import signal
import time
import unittest

from importer.clean import dedupe
from importer.merge import merge_contacts


def slow_dedupe(rows):
    seen, kept = set(), []
    for row in rows:
        if row["email"] not in seen:
            seen.add(row["email"])
            kept.append(row)
    return kept


def slow_merge(existing, uploaded):
    merged = [dict(contact) for contact in existing]
    index = {contact["email"]: contact for contact in merged}
    for row in uploaded:
        match = index.get(row["email"])
        if match is None:
            merged.append(row)
            index[row["email"]] = row
        else:
            match["name"] = row["name"] or match["name"]
            match["phone"] = row["phone"] or match["phone"]
            match["tags"] = sorted(set(match["tags"]) | set(row["tags"]))
    return merged


def rows(count, seed):
    rng = random.Random(seed)
    return [
        {"email": f"user{rng.randint(0, count)}@example.com", "name": rng.choice(["", "N"]) + str(i), "phone": rng.choice(["", "+1"]), "tags": rng.choice([[], ["vip"], ["eu", "vip"]])}
        for i in range(count)
    ]


class HiddenSpeedTest(unittest.TestCase):
    def test_same_result(self):
        uploaded = rows(3000, 1)
        existing = [{"email": f"user{n}@example.com", "name": f"Old {n}", "phone": "9", "tags": ["old"]} for n in range(0, 4000, 2)]
        self.assertEqual(dedupe(copy.deepcopy(uploaded)), slow_dedupe(copy.deepcopy(uploaded)))
        expected = slow_merge(copy.deepcopy(existing), slow_dedupe(copy.deepcopy(uploaded)))
        self.assertEqual(merge_contacts(copy.deepcopy(existing), dedupe(copy.deepcopy(uploaded))), expected)

    def test_large_import_is_fast(self):
        uploaded = rows(60000, 2)
        existing = [{"email": f"user{n}@example.com", "name": "", "phone": "", "tags": []} for n in range(0, 60000, 3)]
        def too_slow(*_):
            raise AssertionError("the import took more than 10 seconds")

        signal.signal(signal.SIGALRM, too_slow)
        signal.alarm(10)
        try:
            started = time.perf_counter()
            merge_contacts(existing, dedupe(uploaded))
        finally:
            signal.alarm(0)
        self.assertLess(time.perf_counter() - started, 3)


if __name__ == "__main__":
    unittest.main()
