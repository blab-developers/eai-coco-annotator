import pytest

import settings_values
from settings_values import get_bool, read_secret


def test_secret_is_the_stripped_content_of_its_file(tmp_path, monkeypatch):
    monkeypatch.setattr(settings_values, "SECRETS_DIRECTORY", tmp_path)
    (tmp_path / "some_secret").write_text("from-the-file\n")
    assert read_secret("some_secret") == "from-the-file"


def test_secret_is_never_read_from_the_environment(tmp_path, monkeypatch):
    monkeypatch.setattr(settings_values, "SECRETS_DIRECTORY", tmp_path)
    monkeypatch.setenv("some_secret", "from-the-environment")
    monkeypatch.setenv("SOME_SECRET", "from-the-environment")
    monkeypatch.setenv("SOME_SECRET_FILE", str(tmp_path / "elsewhere"))
    with pytest.raises(FileNotFoundError, match="some_secret"):
        read_secret("some_secret")


def test_a_missing_secret_file_raises(tmp_path, monkeypatch):
    monkeypatch.setattr(settings_values, "SECRETS_DIRECTORY", tmp_path)
    with pytest.raises(FileNotFoundError, match="some_secret"):
        read_secret("some_secret")


def test_an_empty_secret_file_raises(tmp_path, monkeypatch):
    monkeypatch.setattr(settings_values, "SECRETS_DIRECTORY", tmp_path)
    (tmp_path / "some_secret").write_text("\n")
    with pytest.raises(ValueError, match="empty"):
        read_secret("some_secret")


def test_boolean_takes_the_default_when_unset(monkeypatch):
    monkeypatch.delenv("SOME_SWITCH", raising=False)
    assert get_bool("SOME_SWITCH", True) is True


@pytest.mark.parametrize("value", ["true", "True", "1", "yes", " YES "])
def test_boolean_is_on_for_true_1_yes(monkeypatch, value):
    monkeypatch.setenv("SOME_SWITCH", value)
    assert get_bool("SOME_SWITCH", False) is True


@pytest.mark.parametrize("value", ["false", "False", "0", "no", ""])
def test_boolean_is_off_for_false_0_no_and_empty(monkeypatch, value):
    monkeypatch.setenv("SOME_SWITCH", value)
    assert get_bool("SOME_SWITCH", True) is False


@pytest.mark.parametrize("value", ["maybe", "2", "on", "off", "tru"])
def test_boolean_refuses_any_other_value(monkeypatch, value):
    monkeypatch.setenv("SOME_SWITCH", value)
    with pytest.raises(ValueError, match="SOME_SWITCH"):
        get_bool("SOME_SWITCH", True)
