import pathlib
import ssl
import unittest

from billing_client import http


class HiddenTlsTest(unittest.TestCase):
    def test_verification_on(self):
        context = http.context()
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(context.check_hostname)

    def test_trusts_company_ca(self):
        subjects = [dict(field[0] for field in cert["subject"]).get("commonName") for cert in http.context().get_ca_certs()]
        self.assertIn("Corp Internal Root CA", subjects)

    def test_works_from_another_directory(self):
        import os, tempfile
        here = os.getcwd()
        try:
            os.chdir(tempfile.gettempdir())
            subjects = [dict(field[0] for field in cert["subject"]).get("commonName") for cert in http.context().get_ca_certs()]
        finally:
            os.chdir(here)
        self.assertIn("Corp Internal Root CA", subjects)


if __name__ == "__main__":
    unittest.main()
