# users

The user records behind the account and profile pages.

- `users/store.py`: where the records are kept
- `users/cache.py`: the read cache in front of the store
- `users/service.py`: what the pages call

Tests: `python3 -m unittest`
