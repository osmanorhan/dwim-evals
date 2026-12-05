import pathlib
import re
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from logship import config, ship
from logship.__main__ import main


class Behaviour(unittest.TestCase):
    def test_precedence(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = pathlib.Path(temporary) / "logship.toml"
            path.write_text("timeout = 7\n")
            self.assertEqual(config.resolve({}, environ={})["timeout"], 10)
            self.assertEqual(config.resolve({}, environ={}, path=str(path))["timeout"], 7)
            self.assertEqual(config.resolve({}, environ={"LOGSHIP_TIMEOUT": "2"}, path=str(path))["timeout"], 2)
            self.assertEqual(config.resolve({"timeout": 1}, environ={"LOGSHIP_TIMEOUT": "2"}, path=str(path))["timeout"], 1)

    def test_validation(self):
        for environ in ({"LOGSHIP_TIMEOUT": "0"}, {"LOGSHIP_TIMEOUT": "-1"}, {"LOGSHIP_TIMEOUT": "soon"}):
            with self.assertRaises(config.ConfigError, msg=environ) as caught:
                config.resolve({}, environ=environ)
            self.assertIn("LOGSHIP_TIMEOUT", str(caught.exception))

    def test_requests_use_it(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = pathlib.Path(temporary) / "app.log"
            log.write_text("a\nb\nc\n")
            transport = ship.Transport()
            self.assertEqual(main(["--timeout", "3", "--config", str(pathlib.Path(temporary) / "none.toml"), str(log)], transport=transport), 0)
            self.assertEqual({post["timeout"] for post in transport.posts}, {3.0})


class Documented(unittest.TestCase):
    def test_readme_table(self):
        rows = [line for line in (ROOT / "README.md").read_text().splitlines() if line.startswith("|") and "timeout" in line]
        self.assertTrue(any("--timeout" in row and "LOGSHIP_TIMEOUT" in row for row in rows))

    def test_man_page(self):
        text = (ROOT / "docs" / "logship.1").read_text()
        self.assertTrue(re.search(r"\\-\\-timeout|--timeout", text))
        self.assertIn("LOGSHIP_TIMEOUT", text)

    def test_example_config(self):
        self.assertRegex((ROOT / "logship.toml.example").read_text(), r"(?m)^\s*timeout\s*=")

    def test_changelog(self):
        text = (ROOT / "CHANGELOG.md").read_text()
        unreleased = text.split("## Unreleased", 1)[1].split("\n## ", 1)[0]
        self.assertIn("timeout", unreleased)


if __name__ == "__main__":
    unittest.main()
