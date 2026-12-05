import json
import ssl
import urllib.request

BASE_URL = "https://billing.corp.internal/api/v2"


def context():
    return ssl.create_default_context()


def get(path, opener=urllib.request.urlopen):
    with opener(BASE_URL + path, context=context(), timeout=10) as response:
        return json.loads(response.read())
