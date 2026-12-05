from ... import events, templates
from ...text.render import renderer


def compose(event, context):
    text = templates.load(event, 'long')
    return {"subject": events.get(event).subject, "body": renderer("email")(text, context)}
