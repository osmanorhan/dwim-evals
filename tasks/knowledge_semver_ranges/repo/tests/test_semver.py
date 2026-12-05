import unittest

from lockcheck.semver import satisfies


class Satisfies(unittest.TestCase):
    def test_caret(self):
        self.assertTrue(satisfies("4.21.1", "^4.18.2"))
        self.assertFalse(satisfies("5.0.0", "^4.18.2"))

    def test_tilde(self):
        self.assertTrue(satisfies("1.3.4", "~1.3.0"))
        self.assertFalse(satisfies("1.4.0", "~1.3.0"))

    def test_comparators_and_alternatives(self):
        self.assertTrue(satisfies("2.5.0", ">=2.1.0 <3.0.0 || ^3.2.0"))
        self.assertTrue(satisfies("3.4.0", ">=2.1.0 <3.0.0 || ^3.2.0"))
        self.assertFalse(satisfies("3.1.0", ">=2.1.0 <3.0.0 || ^3.2.0"))


if __name__ == "__main__":
    unittest.main()
