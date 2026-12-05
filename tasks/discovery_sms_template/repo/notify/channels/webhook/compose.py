from ... import events, templates
from ...text import hooks


def compose(event, context):
    text = templates.load(event, 'hook')
    return {"subject": None, "body": hooks.render(text, context)}
