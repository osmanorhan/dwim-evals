FORMATS = {"en": "{:,.2f}", "de": "{:,.2f}"}


def money(amount, language="en"):
    text = FORMATS.get(language, FORMATS["en"]).format(amount)
    return text.replace(",", "X").replace(".", ",").replace("X", ".") if language == "de" else text
