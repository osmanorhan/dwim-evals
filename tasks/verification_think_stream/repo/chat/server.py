import json

from chat.reasoning import ReasoningParser


def relay(chunks, send, started_in_reasoning=False):
    parser = ReasoningParser(started_in_reasoning=started_in_reasoning)
    for chunk in chunks:
        for kind, text in parser.feed(chunk):
            send(json.dumps({"type": kind, "text": text}))
    for kind, text in parser.finish():
        send(json.dumps({"type": kind, "text": text}))
    send(json.dumps({"type": "done"}))
