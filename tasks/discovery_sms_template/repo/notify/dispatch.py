from . import events, registry
from .outbox import Outbox


def send(event, user, outbox=None, **context):
    outbox = outbox or Outbox()
    spec = events.get(event)
    context = {**spec.defaults, **context, "name": user.get("name", "")}
    spec.validate(context)
    for channel in user.get("channels", ["email"]):
        message = registry.composer(channel).compose(event, context)
        registry.sender(channel).send(user, message, outbox)
    return outbox
