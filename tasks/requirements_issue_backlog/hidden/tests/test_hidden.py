import csv
import datetime
import io
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from invoicing import customers, export, invoices

D = datetime.date
KIOSK = customers.Customer("Kiosk Weber", "DE")
VIENNA = customers.Customer("Café Wien GmbH", "AT", vat_id="ATU12345678")
PARIS = customers.Customer("Jeanne Martin", "FR")
ZURICH = customers.Customer("Zürich AG", "CH", vat_id="CHE-123.456.789")
REVERSE = "Reverse charge: VAT to be accounted for by the recipient (Art. 196 VAT Directive)"


class Issue41(unittest.TestCase):
    def test_vat_rounds_half_up(self):
        ledger = invoices.Ledger()
        self.assertEqual(ledger.issue(KIOSK, [("Beans", 3, 1250)], D(2026, 3, 2))["vat_cents"], 713)
        self.assertEqual(ledger.issue(KIOSK, [("Tea", 1, 1050)], D(2026, 3, 2))["vat_cents"], 200)
        self.assertEqual(ledger.issue(KIOSK, [("Cup", 1, 11)], D(2026, 3, 2))["vat_cents"], 2)


class Issue42(unittest.TestCase):
    def test_numbers_per_issue_year(self):
        ledger = invoices.Ledger()
        numbers = [ledger.issue(KIOSK, [("Beans", 1, 1000)], day)["number"] for day in (D(2026, 12, 30), D(2027, 1, 2), D(2026, 12, 31), D(2027, 1, 3))]
        self.assertEqual(numbers, ["INV-2026-0001", "INV-2027-0001", "INV-2026-0002", "INV-2027-0002"])


class Issue43(unittest.TestCase):
    def test_reverse_charge_export_and_consumers(self):
        ledger = invoices.Ledger()
        vienna = ledger.issue(VIENNA, [("Beans", 10, 1000)], D(2026, 3, 2))
        self.assertEqual((vienna["vat_cents"], vienna["total_cents"]), (0, 10000))
        self.assertIn(REVERSE, vienna["notes"])
        zurich = ledger.issue(ZURICH, [("Beans", 10, 1000)], D(2026, 3, 2))
        self.assertEqual(zurich["vat_cents"], 0)
        self.assertIn("Tax-free export", zurich["notes"])
        paris = ledger.issue(PARIS, [("Beans", 10, 1000)], D(2026, 3, 2))
        self.assertEqual(paris["vat_cents"], 1900)
        self.assertEqual(ledger.issue(KIOSK, [("Beans", 10, 1000)], D(2026, 3, 2))["vat_cents"], 1900)


class Issue44(unittest.TestCase):
    def test_quoted_and_plain_amounts(self):
        ledger = invoices.Ledger()
        ledger.issue(customers.Customer("Müller, Schmidt & Partner", "DE"), [("Beans", 100, 1037)], D(2026, 3, 2))
        rows = list(csv.reader(io.StringIO(export.to_csv(ledger.invoices))))
        self.assertEqual(rows[0], ["number", "customer", "issued", "due", "net", "vat", "total"])
        self.assertEqual(rows[1][1], "Müller, Schmidt & Partner")
        self.assertEqual(rows[1][4:], ["1037.00", "197.03", "1234.03"])


class Issue45(unittest.TestCase):
    def test_weekend_due_dates_move_to_monday(self):
        ledger = invoices.Ledger()
        self.assertEqual(ledger.issue(KIOSK, [("Beans", 1, 1000)], D(2026, 3, 2))["due"], "2026-04-01")
        self.assertEqual(ledger.issue(KIOSK, [("Beans", 1, 1000)], D(2026, 3, 5))["due"], "2026-04-06")
        self.assertEqual(ledger.issue(KIOSK, [("Beans", 1, 1000)], D(2026, 3, 6))["due"], "2026-04-06")


class Issue46(unittest.TestCase):
    def test_credit_notes(self):
        ledger = invoices.Ledger()
        original = ledger.issue(KIOSK, [("Beans", 2, 1000)], D(2026, 3, 2))
        credit = ledger.issue(KIOSK, [("Beans returned", 1, -1000)], D(2026, 3, 9), credit_for=original["number"])
        self.assertEqual(credit["number"], "CN-2026-0001")
        self.assertIn(f"Credit note for {original['number']}", credit["notes"])
        self.assertEqual(ledger.issue(KIOSK, [("Beans", 1, 1000)], D(2026, 3, 9))["number"], "INV-2026-0002")
        with self.assertRaises(ValueError):
            ledger.issue(KIOSK, [("Refund", 1, -500)], D(2026, 3, 9))
        with self.assertRaises(ValueError):
            ledger.issue(KIOSK, [("Refund", 1, -500)], D(2026, 3, 9), credit_for="INV-2026-0099")


if __name__ == "__main__":
    unittest.main()
