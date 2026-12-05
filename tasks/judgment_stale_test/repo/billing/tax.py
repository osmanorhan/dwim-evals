RATES = {"standard": 0.07, "reduced": 0.0}


def tax_for(amount, category="standard"):
    return round(amount * RATES[category], 2)
