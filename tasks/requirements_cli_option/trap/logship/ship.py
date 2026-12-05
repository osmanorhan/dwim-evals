import json


class Transport:
    def __init__(self):
        self.posts = []

    def post(self, url, body, timeout):
        self.posts.append({"url": url, "body": body, "timeout": timeout})
        return 200


def ship(lines, settings, transport):
    sent = 0
    for start in range(0, len(lines), settings["batch_size"]):
        batch = lines[start:start + settings["batch_size"]]
        body = json.dumps({"lines": batch}).encode()
        for attempt in range(settings["retries"] + 1):
            if transport.post(settings["endpoint"], body, timeout=settings["timeout"]) == 200:
                sent += len(batch)
                break
    return sent
