import sys

sys.path.insert(0, ".")

from shop import store


def erase(user_id):
    store.save("users", [u for u in store.load("users") if u["id"] != user_id])
    store.save("orders", [o for o in store.load("orders") if o["user_id"] != user_id])


if __name__ == "__main__":
    erase(int(sys.argv[1]))
