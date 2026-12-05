from ... import events, templates
from ...text.render import renderer


def compose(event, context):
    text = templates.load(event, 'short')
    return {"subject": None, "body": renderer("push")(text, context)}
