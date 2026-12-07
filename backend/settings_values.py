import os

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
