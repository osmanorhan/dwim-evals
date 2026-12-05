from .tax import tax_for


def net(line):
    return round(line["price"] * line["qty"], 2)


def line_total(line):
    amount = net(line)
    return round(amount + tax_for(amount, line.get("category", "standard")), 2)


def invoice_total(lines):
    return round(sum(line_total(line) for line in lines), 2)
