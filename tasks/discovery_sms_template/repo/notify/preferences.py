DEFAULT = ["email"]


def channels(user):
    chosen = user.get("channels") or DEFAULT
    return [channel for channel in chosen if channel in ("email", "push", "sms", "webhook")]
