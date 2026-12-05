def clip(text, limit):
    return text if len(text) <= limit else text[: limit - 1] + "\u2026"
