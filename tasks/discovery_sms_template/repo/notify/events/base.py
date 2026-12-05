class Event:
    def __init__(self, name, subject, needs, defaults=None):
        self.name = name
        self.subject = subject
        self.needs = needs
        self.defaults = defaults or {}

    def validate(self, context):
        missing = [key for key in self.needs if key not in context]
        if missing:
            raise KeyError(f"{self.name} needs {', '.join(missing)}")
