import datetime

from invoicing import customers, money

REVERSE_CHARGE = "Reverse charge: VAT to be accounted for by the recipient (Art. 196 VAT Directive)"
EXPORT = "Tax-free export"


class Ledger:
    def __init__(self):
        self.invoices = []
        self.counters = {}

    def issue(self, customer, lines, issued, credit_for=None):
        net = sum(quantity * unit_cents for _, quantity, unit_cents in lines)
        notes = []
        if net < 0:
            if credit_for is None or credit_for not in {invoice["number"] for invoice in self.invoices}:
                raise ValueError(f"a credit note must correct an invoice in the ledger, not {credit_for!r}")
            prefix = "CN"
            notes.append(f"Credit note for {credit_for}")
        else:
            prefix = "INV"
        if customer.country == customers.HOME or (customer.country in customers.EU and not customer.vat_id):
            vat = money.vat_cents(net, customers.RATE)
        elif customer.country in customers.EU:
            vat = 0
            notes.append(REVERSE_CHARGE)
        else:
            vat = 0
            notes.append(EXPORT)
        key = (prefix, issued.year)
        self.counters[key] = self.counters.get(key, 0) + 1
        due = issued + datetime.timedelta(days=30)
        if due.weekday() >= 5:
            due += datetime.timedelta(days=7 - due.weekday())
        invoice = {
            "number": f"{prefix}-{issued.year}-{self.counters[key]:04d}",
            "customer": customer.name,
            "country": customer.country,
            "vat_id": customer.vat_id,
            "issued": issued.isoformat(),
            "due": due.isoformat(),
            "lines": [{"text": text, "quantity": quantity, "unit_cents": unit_cents} for text, quantity, unit_cents in lines],
            "net_cents": net,
            "vat_cents": vat,
            "total_cents": net + vat,
            "notes": notes,
        }
        self.invoices.append(invoice)
        return invoice
