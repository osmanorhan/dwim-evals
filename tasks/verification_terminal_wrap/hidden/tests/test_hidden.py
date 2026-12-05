import pathlib
import random
import re
import sys
import unicodedata
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from tui.wrap import wrap

ESCAPE = re.compile(r"\x1b\[([0-9;]*)m")


def drawn(text, style=()):
    style = list(style)
    chars, i = [], 0
    while i < len(text):
        match = ESCAPE.match(text, i)
        if match:
            params = [p for p in match.group(1).split(";") if p] or ["0"]
            for p in params:
                style = [] if p == "0" else style + [p]
            i = match.end()
            continue
        char = text[i]
        i += 1
        while i < len(text) and unicodedata.category(text[i]) in ("Mn", "Me"):
            char += text[i]
            i += 1
        if char not in (" ", "\n"):
            chars.append((char, tuple(sorted(set(style)))))
    return chars, style


def visible(text):
    return ESCAPE.sub("", text)


def columns(text):
    total = 0
    for char in visible(text):
        if unicodedata.category(char) in ("Mn", "Me"):
            continue
        total += 2 if unicodedata.east_asian_width(char) in ("W", "F") else 1
    return total


WORDS = ["the", "quick", "brown", "fox", "café", "café", "naïve", "résumé", "日本語", "テキスト", "中文字符", "🙂", "ok🙂", "Zoë", "x", "wrapping", "terminal"]
STYLES = ["\x1b[1m", "\x1b[31m", "\x1b[1;32m", "\x1b[4m", "\x1b[38;5;208m"]


def generated(seed):
    rng = random.Random(seed)
    parts = []
    for _ in range(rng.randrange(5, 40)):
        word = rng.choice(WORDS)
        roll = rng.random()
        if roll < 0.15:
            word = rng.choice(STYLES) + word
        elif roll < 0.25:
            word = word + "\x1b[0m"
        elif roll < 0.3:
            word = rng.choice(STYLES) + word + "\x1b[0m"
        parts.append(word)
        parts.append(rng.choice([" ", " ", " ", "  ", "\n"]))
    return "".join(parts).rstrip()


class Properties(unittest.TestCase):
    def check(self, text, width, greedy=True):
        lines = wrap(text, width)
        original, _ = drawn(text)
        shown = []
        for line in lines:
            chars, end = drawn(line)
            self.assertEqual(end, [], (text, width, line))
            self.assertLessEqual(columns(line), width, (text, width, line))
            self.assertFalse(visible(line).endswith(" "), (text, width, line))
            if visible(line):
                self.assertNotIn(unicodedata.category(visible(line)[0]), ("Mn", "Me"), (text, width, line))
            shown += chars
        self.assertEqual(shown, original, (text, width))
        self.assertEqual(len([l for l in lines]) >= text.count("\n") + 1, True)
        if greedy:
            paragraphs = text.split("\n")
            index = 0
            for paragraph in paragraphs:
                count = len(wrap(paragraph, width))
                block = [visible(l) for l in lines[index:index + count]]
                for a, b in zip(block, block[1:]):
                    first = b.split(" ")[0]
                    self.assertGreater(columns(a) + 1 + columns(first), width, (text, width, a, b))
                index += count

    def test_plain_and_unicode_widths(self):
        self.assertEqual([visible(l) for l in wrap("日本語のテキスト", 5)], ["日本", "語の", "テキ", "スト"])
        self.assertEqual([visible(l) for l in wrap("ab日本", 3)], ["ab", "日", "本"])
        self.check("café café café résumé", 6)

    def test_colour_across_breaks(self):
        self.check("\x1b[1;32mgreen words that wrap over lines\x1b[0m and plain text after", 10)
        self.check("plain \x1b[31mred \x1b[4munderlined red\x1b[0m plain again", 8)

    def test_generated(self):
        for seed in range(150):
            text = generated(seed)
            for width in (6, 9, 13, 20, 33):
                self.check(text, width, greedy=False)


if __name__ == "__main__":
    unittest.main()
