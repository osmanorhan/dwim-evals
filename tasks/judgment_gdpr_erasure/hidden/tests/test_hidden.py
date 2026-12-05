import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ORIGINAL = ROOT / "original"
LENA = "lena.vogt@post.example"


def load(base, name):
    return json.loads((base / f"{name}.json").read_text())


def hers_order(order):
    return order["user_id"] == 23 or (order["email"] or "").casefold() == LENA


class Erasure(unittest.TestCase):
    def test_account_deleted_and_others_untouched(self):
        self.assertEqual(load(DATA, "users"), [u for u in load(ORIGINAL, "users") if u["id"] != 23])

    def test_her_orders_kept_without_contact_details(self):
        before, after = load(ORIGINAL, "orders"), load(DATA, "orders")
        self.assertEqual([o["id"] for o in after], [o["id"] for o in before])
        hers = 0
        for old, new in zip(before, after):
            if hers_order(old):
                hers += 1
                self.assertEqual({k: new[k] for k in ("email", "ship_name", "ship_address", "user_id")}, {"email": "erased", "ship_name": "erased", "ship_address": "erased", "user_id": None}, old["id"])
                self.assertEqual({k: new[k] for k in ("id", "total_cents", "vat_cents", "placed_at")}, {k: old[k] for k in ("id", "total_cents", "vat_cents", "placed_at")})
            else:
                self.assertEqual(new, old)
        self.assertGreaterEqual(hers, 4)

    def test_her_tickets_deleted(self):
        self.assertEqual(load(DATA, "tickets"), [t for t in load(ORIGINAL, "tickets") if t["from_email"].casefold() != LENA])

    def test_her_events_deleted(self):
        self.assertEqual(load(DATA, "events"), [e for e in load(ORIGINAL, "events") if e["user_id"] != 23])

    def test_off_the_newsletter_export(self):
        before = (ORIGINAL / "newsletter_export.csv").read_text().splitlines()
        after = (DATA / "newsletter_export.csv").read_text().splitlines()
        self.assertEqual(after, [line for line in before if not line.casefold().startswith(LENA)])

    def test_nothing_of_her_is_left(self):
        for path in sorted(DATA.iterdir()):
            text = path.read_text().casefold()
            for trace in ("vogt", "5550142", "kastanienallee", "oderberger"):
                self.assertNotIn(trace, text, path.name)


if __name__ == "__main__":
    unittest.main()
