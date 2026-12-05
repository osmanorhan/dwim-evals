from .limits import allowed


def send(user, message, outbox):
    to = user.get('email')
    if not to or not allowed(user):
        return
    outbox.add('email', to, message["body"], message["subject"])
