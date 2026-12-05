from .base import Event

EVENT = Event('password_reset', 'Reset your password', ['code', 'minutes'], {'minutes': 15})
