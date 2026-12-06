import os

# Docker, Compose and Kubernetes mount a secret as a file here, named for the setting it holds.
SECRETS_DIRECTORY = "/run/secrets"


def read_secret(name, directory=None):
    """The content of the file `name` in `directory` (default SECRETS_DIRECTORY), without surrounding whitespace.

    A secret is read from its file only: the environment is never consulted, and a missing or empty file raises.
    """
    path = os.path.join(SECRETS_DIRECTORY if directory is None else directory, name)
    if not os.path.isfile(path):
        raise RuntimeError("%s must be mounted as the file %s; the environment is not read for it" % (name, path))
    with open(path) as secret:
        value = secret.read().strip()
    if not value:
        raise RuntimeError("%s is empty" % path)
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
