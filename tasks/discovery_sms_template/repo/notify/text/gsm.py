from string import Template

from .limits import clip

REPLACEMENTS = {
    "\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-",
    "\u0142": "l", "\u0141": "L", "\u0131": "i", "\u015f": "s", "\u015e": "S", "\u011f": "g",
}


def transliterate(text):
    return "".join(REPLACEMENTS.get(char, char) for char in text)


def render(text, context):
    body = Template(transliterate(text)).safe_substitute(context)
    return clip(body, 160)
