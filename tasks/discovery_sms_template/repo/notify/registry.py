import importlib

CHANNELS = ("email", "push", "sms", "webhook")


def composer(channel):
    if channel not in CHANNELS:
        raise ValueError(f"unknown channel {channel}")
    return importlib.import_module(f"notify.channels.{channel}.compose")


def sender(channel):
    return importlib.import_module(f"notify.channels.{channel}.send")
