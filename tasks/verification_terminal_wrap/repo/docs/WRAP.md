# Wrapping text for the terminal

The chat view wraps the model's replies to the terminal's width before it
draws them. Replies contain colour (ANSI SGR escape sequences such as
`\x1b[1;32m` and `\x1b[0m`, from syntax highlighting), accented letters
that may be decomposed (an `e` followed by U+0301), and CJK text and emoji
that take two columns. `tui/wrap.py` does the wrapping:

    wrap(text, width) -> list of lines

## Width

A line's width is what it takes on screen:

- an SGR escape sequence (`ESC [` digits and semicolons `m`) takes 0
  columns;
- a character whose East Asian Width is wide (`W`) or full-width (`F`)
  takes 2;
- a combining mark (Unicode categories Mn and Me) takes 0, and belongs to
  the character before it;
- everything else takes 1.

## Wrapping

- No line is wider than `width`.
- Each `\n` in the text ends a line; text between two of them is wrapped
  on its own.
- Lines break at spaces, and each line holds as many words as fit. The
  spaces where a line breaks are dropped, and lines have no trailing
  spaces. Spaces inside a line, and at the start of a paragraph, stay.
- A word wider than `width` is broken between characters, filling each
  line. A character is never separated from its combining marks, and a
  two-column character that does not fit in the last column moves to the
  next line.

## Colour

Each line is drawn on its own, so a line cannot rely on colour set on an
earlier line, and must not leak colour into what is drawn after it:

- every character is drawn in the colour it has in the text;
- a line that ends while a colour is active ends with `\x1b[0m`;
- the next line starts by setting that colour again (repeating the escape
  sequences that are in effect).
