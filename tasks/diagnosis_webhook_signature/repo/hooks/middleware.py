import json


def parse_json(request):
    if request.headers.get("content-type", "").startswith("application/json"):
        request.json = json.loads(request.body)
        request.body = None
    return request
