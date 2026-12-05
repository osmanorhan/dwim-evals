from .http import get


def invoice(number):
    return get(f"/invoices/{number}")


def open_invoices(customer):
    return [item for item in get(f"/customers/{customer}/invoices") if item["status"] == "open"]
