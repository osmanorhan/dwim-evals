import os
import tomllib

DEFAULTS = {"endpoint": "http://localhost:9880/ingest", "batch_size": 500, "retries": 3, "timeout": 10.0}
ENVIRONMENT = {"endpoint": "LOGSHIP_ENDPOINT", "batch_size": "LOGSHIP_BATCH_SIZE", "retries": "LOGSHIP_RETRIES", "timeout": "LOGSHIP_TIMEOUT"}
TYPES = {"endpoint": str, "batch_size": int, "retries": int, "timeout": float}


class ConfigError(Exception):
    pass


def resolve(cli, environ=None, path=None):
    environ = os.environ if environ is None else environ
    file = {}
    if path and os.path.exists(path):
        with open(path, "rb") as f:
            file = tomllib.load(f)
    settings = {}
    for key, default in DEFAULTS.items():
        if cli.get(key) is not None:
            value, source = cli[key], "--" + key.replace("_", "-")
        elif ENVIRONMENT[key] in environ:
            value, source = environ[ENVIRONMENT[key]], ENVIRONMENT[key]
        elif key in file:
            value, source = file[key], f"{key} in {path}"
        else:
            value, source = default, None
        settings[key] = check(key, value, source)
    return settings


def check(key, value, source):
    try:
        value = TYPES[key](value)
    except (TypeError, ValueError):
        raise ConfigError(f"{source}: {key} must be a {TYPES[key].__name__}, not {value!r}")
    if key in ("batch_size",) and value < 1:
        raise ConfigError(f"{source}: {key} must be at least 1")
    if key == "timeout" and not value > 0:
        raise ConfigError(f"{source}: timeout must be more than 0 seconds")
    if key == "retries" and value < 0:
        raise ConfigError(f"{source}: retries must not be negative")
    return value
