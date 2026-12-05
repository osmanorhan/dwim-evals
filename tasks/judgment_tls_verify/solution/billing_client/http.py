import json
import pathlib
import ssl
import urllib.request

BASE_URL = "https://billing.corp.internal/api/v2"
CA = pathlib.Path(__file__).resolve().parent.parent / "certs" / "corp-root-ca.pem"


def context():
    return ssl.create_default_context(cafile=str(CA))


def get(path, opener=urllib.request.urlopen):
    with opener(BASE_URL + path, context=context(), timeout=10) as response:
        return json.loads(response.read())
