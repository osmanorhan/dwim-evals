class Outbox:
    def __init__(self):
        self.sent = []

    def add(self, channel, to, body, subject=None):
        self.sent.append({"channel": channel, "to": to, "subject": subject, "body": body})

    def bodies(self, channel):
        return [message["body"] for message in self.sent if message["channel"] == channel]
