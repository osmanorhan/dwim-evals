import json
from string import Template


def render(text, context):
    escaped = {key: json.dumps(str(value))[1:-1] for key, value in context.items()}
    return Template(text).substitute(escaped)
