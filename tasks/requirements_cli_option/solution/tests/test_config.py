import unittest

from logship import config


class Resolve(unittest.TestCase):
    def test_defaults(self):
        self.assertEqual(config.resolve({}, environ={}), {"endpoint": "http://localhost:9880/ingest", "batch_size": 500, "retries": 3, "timeout": 10.0})

    def test_command_line_wins(self):
        self.assertEqual(config.resolve({"retries": 1}, environ={"LOGSHIP_RETRIES": "5"})["retries"], 1)

    def test_bad_value(self):
        with self.assertRaises(config.ConfigError):
            config.resolve({}, environ={"LOGSHIP_BATCH_SIZE": "0"})


if __name__ == "__main__":
    unittest.main()
