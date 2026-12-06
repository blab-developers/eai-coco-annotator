import pytest

from settings_values import get_bool, read_secret


def test_secret_is_the_content_of_its_file_without_surrounding_whitespace(tmp_path):
    (tmp_path / "SECRET_KEY").write_text("from-the-file\n")
    assert read_secret("SECRET_KEY", str(tmp_path)) == "from-the-file"


def test_secret_never_comes_from_the_environment(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "from-the-environment")
    with pytest.raises(RuntimeError, match="SECRET_KEY must be mounted"):
        read_secret("SECRET_KEY", str(tmp_path))


def test_an_empty_secret_file_raises(tmp_path):
    (tmp_path / "CELERY_BROKER_URL").write_text("\n")
    with pytest.raises(RuntimeError, match="is empty"):
        read_secret("CELERY_BROKER_URL", str(tmp_path))


def test_file_watcher_is_on_when_unset(monkeypatch):
    monkeypatch.delenv("FILE_WATCHER", raising=False)
    assert get_bool("FILE_WATCHER", True) is True


@pytest.mark.parametrize("value", ["true", "True", "1", "yes", " YES "])
def test_boolean_is_on_for_true_1_yes(monkeypatch, value):
    monkeypatch.setenv("FILE_WATCHER", value)
    assert get_bool("FILE_WATCHER", False) is True


@pytest.mark.parametrize("value", ["false", "False", "0", "no", ""])
def test_boolean_is_off_for_false_0_no_and_empty(monkeypatch, value):
    monkeypatch.setenv("FILE_WATCHER", value)
    assert get_bool("FILE_WATCHER", True) is False


@pytest.mark.parametrize("value", ["maybe", "2", "on", "off", "tru"])
def test_boolean_refuses_any_other_value(monkeypatch, value):
    monkeypatch.setenv("FILE_WATCHER", value)
    with pytest.raises(ValueError, match="FILE_WATCHER"):
        get_bool("FILE_WATCHER", True)
