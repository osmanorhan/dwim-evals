from ..templates import load


def compose_sms(event, context):
    return load(event, "short").format(**context)[:160]
