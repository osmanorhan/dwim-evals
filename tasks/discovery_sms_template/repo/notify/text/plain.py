from .limits import clip


def render(text, context):
    return clip(text.format_map(context), 178)
