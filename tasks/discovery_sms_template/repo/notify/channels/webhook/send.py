from .limits import allowed


def send(user, message, outbox):
    to = user.get('url')
    if not to or not allowed(user):
        return
    outbox.add('webhook', to, message["body"], message["subject"])
