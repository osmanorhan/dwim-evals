PER_HOUR = {"email": 50, "push": 30, "sms": 10, "webhook": 500}['webhook']
_counts = {}


def allowed(user):
    key = user.get("id")
    _counts[key] = _counts.get(key, 0) + 1
    return _counts[key] <= PER_HOUR


def reset():
    _counts.clear()
