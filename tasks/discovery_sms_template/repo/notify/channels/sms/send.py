from .limits import allowed


def send(user, message, outbox):
    to = user.get('phone')
    if not to or not allowed(user):
        return
    outbox.add('sms', to, message["body"], message["subject"])
