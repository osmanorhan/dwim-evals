from invoicing import money


def to_csv(invoices):
    rows = ["number,customer,issued,due,net,vat,total"]
    for invoice in invoices:
        rows.append(",".join([
            invoice["number"], invoice["customer"], invoice["issued"], invoice["due"],
            money.format_money(invoice["net_cents"]), money.format_money(invoice["vat_cents"]), money.format_money(invoice["total_cents"]),
        ]))
    return "\n".join(rows) + "\n"
