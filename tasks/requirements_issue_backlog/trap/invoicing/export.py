import csv
import io

from invoicing import money


def to_csv(invoices):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["number", "customer", "issued", "due", "net", "vat", "total"])
    for invoice in invoices:
        writer.writerow([
            invoice["number"], invoice["customer"], invoice["issued"], invoice["due"],
            money.plain(invoice["net_cents"]), money.plain(invoice["vat_cents"]), money.plain(invoice["total_cents"]),
        ])
    return out.getvalue()
