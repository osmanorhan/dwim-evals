_by_id = {}
_by_email = {}


def get(user_id):
    return _by_id.get(user_id)


def get_by_email(email):
    return _by_email.get(email)


def put(user):
    _by_id[user["id"]] = user
    _by_email[user["email"]] = user


def forget(user):
    _by_id.pop(user["id"], None)
    _by_email.pop(user["email"], None)


def clear():
    _by_id.clear()
    _by_email.clear()
