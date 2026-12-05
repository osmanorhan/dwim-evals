import importlib

from .base import Event


def get(name):
    return importlib.import_module(f"notify.events.{name}").EVENT
