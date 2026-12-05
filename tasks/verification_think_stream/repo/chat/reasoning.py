class ReasoningParser:
    def __init__(self, started_in_reasoning=False):
        self.state = "reasoning" if started_in_reasoning else "start"

    def feed(self, chunk):
        events = []
        if self.state == "start":
            stripped = chunk.lstrip()
            if stripped.startswith("<think>"):
                self.state = "reasoning"
                chunk = stripped[len("<think>"):]
            else:
                self.state = "content"
        if self.state == "reasoning":
            if "</think>" in chunk:
                before, after = chunk.split("</think>", 1)
                events.append(("reasoning", before))
                self.state = "content"
                if after.startswith("\n"):
                    after = after[1:]
                events.append(("content", after))
            else:
                events.append(("reasoning", chunk))
        elif self.state == "content":
            events.append(("content", chunk))
        return [event for event in events if event[1]]

    def finish(self):
        return []
