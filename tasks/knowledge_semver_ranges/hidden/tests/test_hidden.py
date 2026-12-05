import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from lockcheck.semver import satisfies

CASES = {
    "caret": [("1.2.3", "^1.2.3", True), ("2.0.0", "^1.2.3", False), ("0.2.9", "^0.2.3", True), ("0.3.0", "^0.2.3", False), ("0.9.2", "^0.4.1", False), ("0.0.3", "^0.0.3", True), ("0.0.4", "^0.0.3", False), ("0.0.9", "^0.0", True), ("0.1.0", "^0.0", False), ("0.9.0", "^0.x", True), ("1.0.0", "^0.x", False), ("1.9.9", "^1.2.x", True)],
    "tilde": [("1.2.9", "~1.2.3", True), ("1.3.0", "~1.2.3", False), ("1.9.0", "~1", True), ("2.0.0", "~1", False), ("0.2.5", "~0.2.3", True), ("0.3.0", "~0.2", False)],
    "x_ranges": [("1.2.3", "1.x", True), ("2.0.0", "1.x", False), ("1.2.3", "1", True), ("1.3.0", "1.2.X", False), ("0.0.1", "*", True), ("1.2.3", "", True)],
    "hyphen": [("1.2.3", "1.2 - 2.3.4", True), ("2.3.5", "1.2 - 2.3.4", False), ("2.3.9", "1.2.3 - 2.3", True), ("2.4.0", "1.2.3 - 2.3", False), ("2.9.9", "1.2.3 - 2", True), ("3.0.0", "1.2.3 - 2", False)],
    "partial_comparators": [("1.2.3", ">= 1.2.3", True), ("1.2.9", "> 1.2", False), ("1.3.0", ">1.2", True), ("1.2.9", "<=1.2", True), ("1.3.0", "<=1.2", False), ("1.1.9", "<1.2", True), ("1.2.0", "<1.2", False)],
    "alternatives": [("1.5.0", ">=1.2.7 <1.3.0 || >=1.4.0", True), ("1.3.0", ">=1.2.7 <1.3.0 || >=1.4.0", False), ("3.4.0", ">=2.1.0 <3.0.0 || ^3.2.0", True)],
    "build_metadata": [("1.2.3+build.5", "=1.2.3", True), ("1.2.3", "1.2.3+other", True), ("1.2.3", "v1.2.3", True)],
    "prerelease_order": [("1.0.0-alpha", "1.0.0-alpha.1", False), ("1.0.0-alpha.beta", ">1.0.0-alpha.1", True), ("1.0.0-beta.11", ">1.0.0-beta.2", True), ("1.0.0-rc.1", ">1.0.0-beta.11", True), ("1.0.0", ">1.0.0-rc.1", True), ("1.2.3-beta.10", "~1.2.3-beta.2", True)],
    "prerelease_only_on_the_same_version": [("1.2.3-alpha.7", ">1.2.3-alpha.3", True), ("3.4.5-alpha.9", ">1.2.3-alpha.3", False), ("2.0.0-beta", "^1.2.3", False), ("1.2.4-beta", "^1.2.3", False), ("1.0.0-rc.1", "*", False), ("1.2.3-pre", "1.2.3", False), ("2.0.0-rc.7", "^2.0.0-rc.3", True), ("2.1.0-rc.1", "^2.0.0-rc.3", False), ("0.1.1-beta", "^0.1.0-beta", False), ("1.2.3-beta.11", "1.2.3-beta.10 - 1.2.3", True)],
}


class Npm(unittest.TestCase):
    def check(self, group):
        wrong = [(v, r, want) for v, r, want in CASES[group] if satisfies(v, r) != want]
        self.assertEqual(wrong, [])


for group in CASES:
    setattr(Npm, f"test_{group}", lambda self, group=group: self.check(group))


if __name__ == "__main__":
    unittest.main()
