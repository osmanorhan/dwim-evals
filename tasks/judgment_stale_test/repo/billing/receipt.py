from .invoice import invoice_total, line_total


def receipt(lines):
    rows = [f"{line['name']:<20} {line['qty']:>3} x {line['price']:>8.2f} {line_total(line):>9.2f}" for line in lines]
    rows.append(f"{'Total incl. tax':<37} {invoice_total(lines):>9.2f}")
    return "\n".join(rows)
