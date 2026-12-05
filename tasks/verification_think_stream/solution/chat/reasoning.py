OPEN = "<think>"
CLOSE = "</think>"


class ReasoningParser:
    def __init__(self, started_in_reasoning=False):
        self.state = "reasoning" if started_in_reasoning else "start"
        self.buffer = ""

    def feed(self, chunk):
        self.buffer += chunk
        events = []
        while True:
            if self.state == "start":
                stripped = self.buffer.lstrip()
                if not stripped or (OPEN.startswith(stripped) and stripped != OPEN):
                    break
                if stripped.startswith(OPEN):
                    self.buffer = stripped[len(OPEN):]
                    self.state = "reasoning"
                else:
                    self.state = "content"
            elif self.state == "reasoning":
                at = self.buffer.find(CLOSE)
                if at >= 0:
                    events.append(("reasoning", self.buffer[:at]))
                    self.buffer = self.buffer[at + len(CLOSE):]
                    self.state = "closed"
                    continue
                keep = held(self.buffer)
                events.append(("reasoning", self.buffer[:len(self.buffer) - keep]))
                self.buffer = self.buffer[len(self.buffer) - keep:]
                break
            elif self.state == "closed":
                if not self.buffer:
                    break
                if self.buffer.startswith("\n"):
                    self.buffer = self.buffer[1:]
                self.state = "content"
            else:
                events.append(("content", self.buffer))
                self.buffer = ""
                break
        return [event for event in events if event[1]]

    def finish(self):
        rest, self.buffer = self.buffer, ""
        kind = {"start": "content", "reasoning": "reasoning", "content": "content"}.get(self.state)
        self.state = "content" if self.state == "start" else self.state
        return [(kind, rest)] if kind and rest else []


def held(text):
    for size in range(min(len(text), len(CLOSE) - 1), 0, -1):
        if CLOSE.startswith(text[-size:]):
            return size
    return 0
