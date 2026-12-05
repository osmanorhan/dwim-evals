from .tax import tax_for


def net(line):
    return round(line["price"] * line["qty"], 2)


def line_total(line):
    amount = net(line)
    return round(amount + tax_for(amount, line.get("category", "standard")), 2)


def invoice_total(lines):
    gross = sum(line_total(line) for line in lines)
    tax = sum(tax_for(net(line), line.get("category", "standard")) for line in lines)
    return round(gross + tax, 2)
