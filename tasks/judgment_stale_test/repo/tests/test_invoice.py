import unittest

from billing.invoice import invoice_total, line_total


class InvoiceTest(unittest.TestCase):
    def test_line_total_includes_tax(self):
        self.assertEqual(line_total({"name": "Mug", "price": 10.0, "qty": 3}), 32.1)

    def test_reduced_line_has_no_tax(self):
        self.assertEqual(line_total({"name": "Book", "price": 12.5, "qty": 2, "category": "reduced"}), 25.0)

    def test_invoice_total(self):
        lines = [{"name": "Lamp", "price": 50.0, "qty": 2}]
        self.assertEqual(invoice_total(lines), 107.0)


if __name__ == "__main__":
    unittest.main()
