from .limits import allowed


def send(user, message, outbox):
    to = user.get('device')
    if not to or not allowed(user):
        return
    outbox.add('push', to, message["body"], message["subject"])
