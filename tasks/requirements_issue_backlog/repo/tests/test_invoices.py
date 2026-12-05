import datetime
import unittest

from invoicing import customers, export, invoices, money


class Invoices(unittest.TestCase):
    def test_a_domestic_invoice(self):
        ledger = invoices.Ledger()
        invoice = ledger.issue(customers.Customer("Kiosk Weber", "DE"), [("Coffee beans", 3, 1250)], datetime.date(2026, 3, 2))
        self.assertEqual(invoice["net_cents"], 3750)
        self.assertEqual(invoice["vat_cents"], 712)
        self.assertEqual(invoice["total_cents"], 4462)

    def test_money(self):
        self.assertEqual(money.format_money(123456), "1.234,56 EUR")

    def test_export_header(self):
        self.assertTrue(export.to_csv([]).startswith("number,customer"))


if __name__ == "__main__":
    unittest.main()
