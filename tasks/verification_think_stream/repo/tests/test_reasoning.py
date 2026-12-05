import unittest

from chat.reasoning import ReasoningParser


def parse(text, **options):
    parser = ReasoningParser(**options)
    events = parser.feed(text) + parser.finish()
    reasoning = "".join(text for kind, text in events if kind == "reasoning")
    content = "".join(text for kind, text in events if kind == "content")
    return reasoning, content


class Reasoning(unittest.TestCase):
    def test_reasoning_then_answer(self):
        self.assertEqual(parse("<think>2+2 is 4</think>\nIt is 4."), ("2+2 is 4", "It is 4."))

    def test_no_reasoning(self):
        self.assertEqual(parse("Hello there."), ("", "Hello there."))

    def test_tags_in_the_answer_are_text(self):
        self.assertEqual(parse("<think>hm</think>\nUse <think> tags."), ("hm", "Use <think> tags."))

    def test_started_in_reasoning(self):
        self.assertEqual(parse("thinking</think>\nanswer", started_in_reasoning=True), ("thinking", "answer"))


if __name__ == "__main__":
    unittest.main()
