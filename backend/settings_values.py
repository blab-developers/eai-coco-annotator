import os
from pathlib import Path

# Where the deployment mounts its secrets, one read-only file per secret. Tests point this at a temporary directory.
SECRETS_DIRECTORY = Path("/run/secrets")


def read_secret(name):
    """The secret `name`: the content, stripped, of the file SECRETS_DIRECTORY/`name`.

    A secret is never read from the environment and has no default, so a missing or empty file raises at start-up
    instead of leaving the app running on a guessable value.
    """
    path = SECRETS_DIRECTORY / name
    if not path.is_file():
        raise FileNotFoundError("the secret file %s is missing" % path)
    value = path.read_text().strip()
    if not value:
        raise ValueError("the secret file %s is empty" % path)
    return value


_TRUE = ("true", "1", "yes")
_FALSE = ("false", "0", "no", "")


def get_bool(key, default_value):
    """The boolean setting `key`: `default_value` when it is unset, else true/1/yes (on) or false/0/no/empty (off).

    The comparison ignores case. Any other value raises at start-up: a misspelt switch must not read as on or off.
    """
    if key not in os.environ:
        return default_value
    value = os.environ[key].strip().lower()
    if value in _TRUE:
        return True
    if value in _FALSE:
        return False
    raise ValueError("%s must be one of true, 1, yes, false, 0, no or empty, got %r" % (key, os.environ[key]))
