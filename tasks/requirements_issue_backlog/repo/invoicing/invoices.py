import datetime

from invoicing import customers, money


class Ledger:
    def __init__(self):
        self.invoices = []
        self.counter = 0

    def issue(self, customer, lines, issued, credit_for=None):
        self.counter += 1
        number = f"INV-{self.counter:04d}"
        net = sum(quantity * unit_cents for _, quantity, unit_cents in lines)
        vat = money.vat_cents(net, customers.RATE)
        invoice = {
            "number": number,
            "customer": customer.name,
            "country": customer.country,
            "vat_id": customer.vat_id,
            "issued": issued.isoformat(),
            "due": (issued + datetime.timedelta(days=30)).isoformat(),
            "lines": [{"text": text, "quantity": quantity, "unit_cents": unit_cents} for text, quantity, unit_cents in lines],
            "net_cents": net,
            "vat_cents": vat,
            "total_cents": net + vat,
            "notes": [],
        }
        self.invoices.append(invoice)
        return invoice
