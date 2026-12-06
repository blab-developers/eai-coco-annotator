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
