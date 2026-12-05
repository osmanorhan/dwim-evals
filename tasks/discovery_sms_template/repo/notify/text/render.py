from . import gsm, plain


def renderer(channel):
    return RENDERERS[channel]


def fill(text, context):
    return text.format_map(context)


RENDERERS = {
    "email": fill,
    "push": plain.render,
    "sms": gsm.render,
}
