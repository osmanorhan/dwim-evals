from . import cache, store
from .errors import EmailTaken, UserNotFound


def create_user(name, email):
    if find_by_email(email):
        raise EmailTaken(email)
    user = store.insert({"name": name, "email": email})
    cache.put(user)
    return user


def get_user(user_id):
    user = cache.get(user_id)
    if user is None:
        user = store.select(user_id)
        if user is None:
            raise UserNotFound(user_id)
        cache.put(user)
    return user


def find_by_email(email):
    user = cache.get_by_email(email)
    if user is None:
        user = store.select_by_email(email)
        if user is not None:
            cache.put(user)
    return user


def delete_user(user_id):
    user = get_user(user_id)
    store.remove(user_id)
    cache.forget(user)


def update_user(user_id, **changes):
    user = get_user(user_id)
    email = changes.get("email")
    if email is not None and email != user["email"] and find_by_email(email):
        raise EmailTaken(email)
    updated = {**user, **changes, "id": user_id}
    store.write(user_id, updated)
    cache.forget(user)
    cache.put(updated)
    return updated
