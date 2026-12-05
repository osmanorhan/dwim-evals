import unittest

from tui.wrap import wrap


class Wrap(unittest.TestCase):
    def test_words(self):
        self.assertEqual(wrap("the quick brown fox jumps over the lazy dog", 15), ["the quick brown", "fox jumps over", "the lazy dog"])

    def test_paragraphs(self):
        self.assertEqual(wrap("one two\n\nthree", 20), ["one two", "", "three"])

    def test_long_word(self):
        self.assertEqual(wrap("abcdefghij", 4), ["abcd", "efgh", "ij"])


if __name__ == "__main__":
    unittest.main()
