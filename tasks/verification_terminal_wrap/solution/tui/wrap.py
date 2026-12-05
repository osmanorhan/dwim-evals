import re
import unicodedata

ESCAPE = re.compile(r"\x1b\[[0-9;]*m")
RESET = "\x1b[0m"


def wrap(text, width):
    lines = []
    style = []
    for paragraph in text.split("\n"):
        style = emit(paragraph, width, style, lines)
    return lines


def emit(paragraph, width, style, lines):
    current, used = [], 0
    opening = "".join(style)
    pending = []
    started = True

    def finish():
        nonlocal current, used, opening
        body = "".join(text for text, _ in current)
        state = advance(style, body)
        lines.append(opening + body + (RESET if state else ""))
        style[:] = state
        opening = "".join(state)
        current, used = [], 0

    style = list(style)
    for kind, units in segments(paragraph):
        if kind == "space":
            pending = units
            continue
        size = sum(w for _, w in units)
        gap = sum(w for _, w in pending) if (current or started) else 0
        if used + gap + size <= width:
            if current or started:
                current += pending
                used += gap
            current += units
            used += size
        else:
            if current:
                finish()
            started = False
            for unit in units:
                if used + unit[1] > width and current:
                    finish()
                current.append(unit)
                used += unit[1]
        pending = []
        started = False
    finish()
    return style


def segments(paragraph):
    units = cells(paragraph)
    result, run, kind = [], [], None
    for unit in units:
        unit_kind = "space" if unit[0] == " " else "word"
        if unit_kind != kind and run:
            result.append((kind, run))
            run = []
        kind = unit_kind
        run.append(unit)
    if run:
        result.append((kind, run))
    merged = []
    for kind, run in result:
        if merged and kind == "word" and merged[-1][0] == "word":
            merged[-1] = ("word", merged[-1][1] + run)
        else:
            merged.append((kind, run))
    return merged


def cells(text):
    units, i, prefix = [], 0, ""
    while i < len(text):
        match = ESCAPE.match(text, i)
        if match:
            prefix += match.group()
            i = match.end()
            continue
        char = text[i]
        i += 1
        if char == " ":
            units.append((" ", 1))
            continue
        while i < len(text) and unicodedata.category(text[i]) in ("Mn", "Me"):
            char += text[i]
            i += 1
        units.append((prefix + char, columns(char[0])))
        prefix = ""
    if prefix:
        units.append((prefix, 0))
    return units


def columns(char):
    if unicodedata.category(char) in ("Mn", "Me"):
        return 0
    return 2 if unicodedata.east_asian_width(char) in ("W", "F") else 1


def advance(style, text):
    state = list(style)
    for match in ESCAPE.finditer(text):
        if match.group() in (RESET, "\x1b[m"):
            state = []
        else:
            state.append(match.group())
    return state
