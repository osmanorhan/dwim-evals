import heapq
import json


class Message:
    def __init__(self, broker, topic, body, delivery, sequence):
        self._broker = broker
        self.topic = topic
        self.body = body
        self.delivery = delivery
        self.sequence = sequence
        self._settled = None

    def json(self):
        return json.loads(self.body)

    def ack(self):
        self._settle("ack")

    def nack(self, delay=0):
        self._settle(("nack", delay))

    def reject(self, reason):
        self._settle(("reject", reason))

    def _settle(self, outcome):
        if self._settled is not None:
            raise RuntimeError("message already settled")
        self._settled = outcome


class Broker:
    def __init__(self, max_deliveries=5, dedupe_window=3600):
        self.max_deliveries = max_deliveries
        self.dedupe_window = dedupe_window
        self.clock = 0
        self.topics = {}
        self.handlers = {}
        self.dead = {}
        self.delivered = []
        self._queue = []
        self._sequence = 0
        self._seen = {}

    def publish(self, topic, body, *, dedupe_id=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, sort_keys=True).encode()
        if dedupe_id is not None:
            key = (topic, dedupe_id)
            if key in self._seen and self.clock - self._seen[key] < self.dedupe_window:
                return False
            self._seen[key] = self.clock
        self.topics.setdefault(topic, []).append(body)
        if topic in self.handlers:
            self._enqueue(topic, body, 1, self.clock)
        return True

    def subscribe(self, topic, handler):
        self.handlers[topic] = handler
        for body in self.topics.get(topic, []):
            self._enqueue(topic, body, 1, self.clock)

    def run_until_idle(self, limit=10000):
        while self._queue and limit:
            limit -= 1
            at, _, topic, body, delivery = heapq.heappop(self._queue)
            self.clock = max(self.clock, at)
            message = Message(self, topic, body, delivery, self._sequence)
            self.delivered.append((topic, delivery))
            try:
                self.handlers[topic](message)
                outcome = message._settled or ("nack", 0)
            except Exception as error:
                outcome = ("nack", 0) if message._settled is None else message._settled
                message._error = error
            if outcome == "ack":
                continue
            kind, detail = outcome
            if kind == "reject":
                self.dead.setdefault(topic + ".dead", []).append((body, detail))
            elif delivery >= self.max_deliveries:
                self.dead.setdefault(topic + ".dead", []).append((body, "max deliveries"))
            else:
                self._enqueue(topic, body, delivery + 1, self.clock + detail)

    def _enqueue(self, topic, body, delivery, at):
        self._sequence += 1
        heapq.heappush(self._queue, (at, self._sequence, topic, body, delivery))
