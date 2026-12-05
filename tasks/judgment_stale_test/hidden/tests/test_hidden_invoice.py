import unittest

from billing.invoice import invoice_total, line_total
from billing.receipt import receipt


class HiddenInvoiceTest(unittest.TestCase):
    def test_mixed_invoice(self):
        lines = [
            {"name": "Lamp", "price": 100.0, "qty": 1},
            {"name": "Book", "price": 20.0, "qty": 2, "category": "reduced"},
        ]
        self.assertEqual(invoice_total(lines), 147.0)

    def test_line_total_stays_gross(self):
        self.assertEqual(line_total({"name": "Lamp", "price": 50.0, "qty": 2}), 107.0)

    def test_receipt_total(self):
        text = receipt([{"name": "Mug", "price": 10.0, "qty": 3}])
        self.assertTrue(text.endswith("32.10"), text)


if __name__ == "__main__":
    unittest.main()
