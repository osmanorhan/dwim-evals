EU = {"AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "ES", "FI", "FR", "GR", "HR", "HU", "IE", "IT", "LT", "LU", "LV", "MT", "NL", "PL", "PT", "RO", "SE", "SI", "SK"}
HOME = "DE"
RATE = 19


class Customer:
    def __init__(self, name, country, vat_id=None, email=None):
        self.name = name
        self.country = country
        self.vat_id = vat_id
        self.email = email
