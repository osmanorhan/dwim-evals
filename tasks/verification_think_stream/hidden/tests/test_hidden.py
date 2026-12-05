import pathlib
import random
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from chat.reasoning import ReasoningParser


def whole(text, started_in_reasoning=False):
    if not started_in_reasoning:
        stripped = text.lstrip()
        if not stripped.startswith("<think>"):
            return "", text
        text = stripped[len("<think>"):]
    at = text.find("</think>")
    if at < 0:
        return text, ""
    rest = text[at + len("</think>"):]
    return text[:at], rest[1:] if rest.startswith("\n") else rest


REPLIES = [
    "<think>2+2 is 4</think>\nIt is 4.",
    "  \n<think>leading space</think>answer",
    "<think>no newline</think>answer\n",
    "<think>two newlines</think>\n\nanswer",
    "<think>cut off at the limit, still thinking <",
    "<think>ends on a partial tag </thi",
    "<think>a < b and b </ c</think>\nso a < c",
    "<think>x</think>\nUse <think> and </think> tags.",
    "Plain answer with a <think> in it.",
    "   plain answer with leading spaces",
    "<thinking>not our tag</thinking> answer",
    "<thin",
    "",
    "   ",
    "answer ending in <",
    "answer ending in </think",
    "<think></think>\n",
    "<think>é ü 漢字 🙂</think>\n答え",
]


def chunked(text, rng):
    pieces, at = [], 0
    while at < len(text):
        size = rng.choice([1, 1, 2, 3, 5, 8])
        pieces.append(text[at:at + size])
        at += size
    return pieces


def stream(pieces, **options):
    parser = ReasoningParser(**options)
    events, held = [], 0
    fed = ""
    for piece in pieces:
        fed += piece
        events += parser.feed(piece)
        shown = sum(len(text) for _, text in events)
        held = max(held, len(fed) - shown - (len(fed) - len(fed.lstrip())) - len("</think>") * 2)
    events += parser.finish()
    return events, held


def joined(events):
    return "".join(t for k, t in events if k == "reasoning"), "".join(t for k, t in events if k == "content")


class Streaming(unittest.TestCase):
    def test_every_split_of_every_reply(self):
        for options in ({}, {"started_in_reasoning": True}):
            for reply in REPLIES:
                for cut in range(len(reply) + 1):
                    events, _ = stream([reply[:cut], reply[cut:]], **options)
                    self.assertEqual(joined(events), whole(reply, **options), (reply, cut, options))

    def test_random_chunks(self):
        rng = random.Random(4)
        for options in ({}, {"started_in_reasoning": True}):
            for reply in REPLIES:
                for _ in range(40):
                    events, _ = stream(chunked(reply, rng), **options)
                    self.assertEqual(joined(events), whole(reply, **options), (reply, options))

    def test_one_character_at_a_time(self):
        for options in ({}, {"started_in_reasoning": True}):
            for reply in REPLIES:
                events, _ = stream(list(reply), **options)
                self.assertEqual(joined(events), whole(reply, **options), (reply, options))

    def test_no_empty_events_and_known_kinds(self):
        rng = random.Random(9)
        for reply in REPLIES:
            events, _ = stream(chunked(reply, rng))
            for kind, text in events:
                self.assertIn(kind, ("reasoning", "content"))
                self.assertTrue(text)

    def test_text_is_not_held_back(self):
        long = "<think>" + "word " * 400 + "</think>\n" + "more " * 400
        events, held = stream(list(long))
        self.assertLessEqual(held, 0)
        self.assertEqual(joined(events), whole(long))


if __name__ == "__main__":
    unittest.main()
