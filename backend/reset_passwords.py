"""Give a temporary password to every user whose stored hash the installed Werkzeug cannot verify.

Run it inside a COCO Annotator container (docs/password-reset.md):

    python -m reset_passwords --dry-run
    python -m reset_passwords --output /tmp/temporary-passwords.json

A temporary password goes to the output file and nowhere else: it is never printed or logged.
"""

import argparse
import os
import secrets
import sys
from pathlib import Path

from pydantic import BaseModel, ConfigDict
from werkzeug.security import check_password_hash, generate_password_hash

from database import UserModel, connect_mongo

_STRICT = ConfigDict(extra="forbid", hide_input_in_errors=True)


class Arguments(BaseModel):
    model_config = _STRICT

    dry_run: bool
    output: Path | None


class StoredUser(BaseModel):
    """What the database holds about one user's sign-in."""

    model_config = _STRICT

    username: str
    password: str | None


class TemporaryPassword(BaseModel):
    model_config = _STRICT

    username: str
    password: str


class TemporaryPasswords(BaseModel):
    """The content of the output file."""

    model_config = _STRICT

    users: list[TemporaryPassword]


def can_verify(stored):
    """Whether Werkzeug can check a password against the stored hash, found by asking it."""
    # Without its two separators Werkzeug answers False to every password rather than raising
    if stored is None or stored.count("$") < 2:
        return False
    try:
        check_password_hash(stored, "")
    except ValueError:  # a hash method this Werkzeug does not have
        return False
    return True


def locked_out_users():
    users = (StoredUser(username=user.username, password=user.password)
             for user in UserModel.objects.only("username", "password").order_by("username"))
    return [user for user in users if not can_verify(user.password)]


def write_new_file(path, content):
    """Create `path`, readable and writable by its owner alone. Raises FileExistsError rather than overwrite."""
    path.touch(mode=0o600, exist_ok=False)
    path.chmod(0o600)
    with path.open("w", encoding="utf-8") as file:
        file.write(content)
        file.flush()
        os.fsync(file.fileno())


def reset(users, output):
    """Reset `users`, writing their temporary passwords to `output` first: a password that is set is never lost.

    Returns the names of the users whose stored hash changed meanwhile, who were left alone.
    """
    temporary = TemporaryPasswords(
        users=[TemporaryPassword(username=user.username, password=secrets.token_urlsafe(15)) for user in users])
    write_new_file(output, temporary.model_dump_json(indent=2) + "\n")

    skipped = []
    for user, new in zip(users, temporary.users, strict=True):
        matched = UserModel.objects(username=user.username, password=user.password).update_one(
            set__password=generate_password_hash(new.password))
        if not matched:
            skipped.append(user.username)
    return skipped


def parse_arguments(argv):
    parser = argparse.ArgumentParser(prog="python -m reset_passwords", description=__doc__.splitlines()[0])
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--dry-run", action="store_true", help="list the affected users and change nothing")
    action.add_argument("--output", type=Path, help="reset them, and write their temporary passwords to this new file")
    return Arguments.model_validate(vars(parser.parse_args(argv)))


def main(argv=None):
    arguments = parse_arguments(argv)
    connect_mongo("reset_passwords")
    users = locked_out_users()

    if not users:
        print("No user needs a new password.")
        return 0

    if arguments.dry_run:
        print(f"{len(users)} user(s) need a new password:")
        for user in users:
            print(user.username)
        return 0

    try:
        skipped = reset(users, arguments.output)
    except FileExistsError:
        print(f"{arguments.output} exists already. Nothing was changed.", file=sys.stderr)
        return 1

    print(f"Reset {len(users) - len(skipped)} password(s). The temporary passwords are in {arguments.output}")
    if skipped:
        print(f"Changed by someone else meanwhile, so their entries in the file do not work: {', '.join(skipped)}",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
