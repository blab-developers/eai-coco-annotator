import hmac
import json
import stat

import pytest
from werkzeug.security import check_password_hash, generate_password_hash

import reset_passwords
from database import UserModel
from webserver import app

OLD_PASSWORD = "the-old-password"


def _old_hash(password):
    """The form the previous release stored: "sha256$salt$HMAC". Werkzeug 3 no longer reads it."""
    return f"sha256$Ab3dEf9h${hmac.new(b'Ab3dEf9h', password.encode(), 'sha256').hexdigest()}"


@pytest.fixture
def users(client):
    UserModel.objects.delete()
    stored = {
        "admin": _old_hash(OLD_PASSWORD),
        "labeller": _old_hash(OLD_PASSWORD),
        "no-separators": "plain",
        "current": generate_password_hash("kept-password"),
        "pbkdf2": generate_password_hash("kept-password", method="pbkdf2:sha256:1000"),
    }
    for name, password in stored.items():
        UserModel(username=name, password=password, is_admin=name == "admin").save()
    yield stored
    UserModel.objects.delete()


def _stored():
    return {user.username: user.password for user in UserModel.objects}


def _login(username, password):
    return app.test_client().post("/api/user/login", json={"username": username, "password": password})


def test_the_old_hash_locks_its_user_out(users):
    assert _login("admin", OLD_PASSWORD).status_code == 500


def test_a_dry_run_lists_the_affected_users_and_changes_nothing(users, tmp_path, capsys):
    assert reset_passwords.main(["--dry-run"]) == 0

    assert capsys.readouterr().out.splitlines()[1:] == ["admin", "labeller", "no-separators"]
    assert _stored() == users
    assert list(tmp_path.iterdir()) == []


def test_only_the_affected_users_get_a_temporary_password_that_signs_them_in(users, tmp_path, capsys, caplog):
    output = tmp_path / "passwords.json"

    assert reset_passwords.main(["--output", str(output)]) == 0

    temporary = {entry["username"]: entry["password"] for entry in json.loads(output.read_text())["users"]}
    assert sorted(temporary) == ["admin", "labeller", "no-separators"]
    assert len(set(temporary.values())) == 3
    assert stat.S_IMODE(output.stat().st_mode) == 0o600
    for username, password in temporary.items():
        assert check_password_hash(_stored()[username], password)
        assert _login(username, password).status_code == 200
    assert (_stored()["current"], _stored()["pbkdf2"]) == (users["current"], users["pbkdf2"])

    printed = capsys.readouterr()
    for password in temporary.values():
        assert password not in printed.out + printed.err + caplog.text


def test_running_it_again_changes_nothing(users, tmp_path, capsys):
    reset_passwords.main(["--output", str(tmp_path / "first.json")])
    after_first = _stored()

    assert reset_passwords.main(["--output", str(tmp_path / "second.json")]) == 0

    assert _stored() == after_first
    assert not (tmp_path / "second.json").exists()
    assert "No user needs a new password." in capsys.readouterr().out


def test_an_existing_file_is_not_overwritten_and_nothing_is_changed(users, tmp_path):
    output = tmp_path / "passwords.json"
    output.write_text("keep me")

    assert reset_passwords.main(["--output", str(output)]) == 1

    assert output.read_text() == "keep me"
    assert _stored() == users


def test_a_password_changed_meanwhile_is_left_alone(users, tmp_path, monkeypatch):
    changed = generate_password_hash("chosen-meanwhile")
    write = reset_passwords.write_new_file

    def change_while_writing(path, content):
        write(path, content)
        UserModel.objects(username="labeller").update_one(set__password=changed)

    monkeypatch.setattr(reset_passwords, "write_new_file", change_while_writing)

    assert reset_passwords.main(["--output", str(tmp_path / "passwords.json")]) == 1
    assert _stored()["labeller"] == changed


@pytest.mark.parametrize("argv", [[], ["--dry-run", "--output", "x.json"]])
def test_exactly_one_action_is_required(argv):
    with pytest.raises(SystemExit):
        reset_passwords.main(argv)
