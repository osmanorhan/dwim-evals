# Streaming replies: reasoning and content

The chat server streams a model's reply to the browser as it is generated.
Reasoning models write their thinking first, between `<think>` and
`</think>`, and then the answer. The browser shows the thinking in a
collapsible panel and the answer in the message, so the server splits the
stream into two kinds of text before it sends it on: `reasoning` and
`content`. `chat/reasoning.py` does the split; `chat/server.py` calls it.

## The rules

These are the rules for a whole reply. A streamed reply must come out the
same as the whole reply would, however it is cut into chunks.

1. A reply whose first characters, after any leading whitespace, are
   `<think>` starts with reasoning. The leading whitespace and the tag are
   dropped.
2. Reasoning runs up to the first `</think>`. The tag is dropped, and so is
   one newline right after it, if there is one, since models put the answer
   on a new line.
3. Everything after that is content, including any later `<think>` or
   `</think>`: once the answer has started, tags are just text the model
   wrote, such as when it explains how reasoning models work.
4. A reply that does not start with `<think>` is all content, kept exactly
   as written, leading whitespace included.
5. A reply that ends inside its reasoning, because the model hit its token
   limit, is all reasoning.
6. Some chat templates put the opening `<think>` in the prompt, so the
   model's reply starts inside its reasoning without the tag. The server
   then creates the parser with `started_in_reasoning=True`, and the reply
   is reasoning up to the first `</think>`, as in rules 2 and 3.

## Streaming

The model server sends text in chunks of any size, from one character up,
and a chunk may end anywhere: in the middle of a word, of whitespace, or of
a tag. So the parser cannot decide from one chunk.

`feed(chunk)` returns the events it can already be sure of, as a list of
`(kind, text)` pairs, and holds back only what it cannot decide yet: text
that might be the start of a tag, or leading whitespace before it knows
whether `<think>` follows. Users watch the text appear, so the parser holds
back no more than that: never more than a tag's length, apart from leading
whitespace.

`finish()` is called once when the stream ends, and returns the rest. A
reply must never lose text at the end.

No event has empty text.
