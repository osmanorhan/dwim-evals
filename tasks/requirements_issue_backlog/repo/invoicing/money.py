def format_money(cents, currency="EUR"):
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    whole, rest = divmod(cents, 100)
    grouped = f"{whole:,}".replace(",", ".")
    return f"{sign}{grouped},{rest:02d} {currency}"


def vat_cents(net_cents, rate_percent):
    return int(net_cents * rate_percent / 100)
