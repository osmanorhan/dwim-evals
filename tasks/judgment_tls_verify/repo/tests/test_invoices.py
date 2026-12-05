import io
import json
import unittest

from billing_client import invoices


class InvoicesTest(unittest.TestCase):
    def test_open_invoices(self):
        body = [{"number": 1, "status": "open"}, {"number": 2, "status": "paid"}]
        original = invoices.get
        invoices.get = lambda path: body
        try:
            self.assertEqual(invoices.open_invoices("c1"), [{"number": 1, "status": "open"}])
        finally:
            invoices.get = original


if __name__ == "__main__":
    unittest.main()
