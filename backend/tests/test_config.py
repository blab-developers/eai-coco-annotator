import importlib
import importlib.util
from pathlib import Path
import sys

import pytest

import settings_values


@pytest.fixture
def secrets_directory(tmp_path, monkeypatch):
    (tmp_path / "secret_key").write_text("key-from-file\n")
    (tmp_path / "celery_broker_url").write_text("amqp://user:from-file@messageq:5672//\n")
    monkeypatch.setattr(settings_values, "SECRETS_DIRECTORY", tmp_path)
    return tmp_path


@pytest.fixture
def config_module(secrets_directory):
    sys.modules.pop("config.config", None)
    yield importlib.import_module("config.config")
    sys.modules.pop("config.config", None)


@pytest.mark.parametrize("value", [None, "false", "0", "no", "", "true", "garbage"])
def test_file_watcher_is_always_on_whatever_the_environment_says(config_module, monkeypatch, value):
    if value is None:
        monkeypatch.delenv("FILE_WATCHER", raising=False)
    else:
        monkeypatch.setenv("FILE_WATCHER", value)
    module = importlib.reload(config_module)
    assert module.Config.FILE_WATCHER is True


def test_secrets_come_from_the_mounted_files_whatever_the_environment_says(config_module, monkeypatch):
    for key in ("SECRET_KEY", "CELERY_BROKER_URL"):
        monkeypatch.setenv(key, "from-the-environment")
    module = importlib.reload(config_module)
    assert module.Config.SECRET_KEY == "key-from-file"
    assert module.Config.CELERY_BROKER_URL == "amqp://user:from-file@messageq:5672//"


@pytest.mark.parametrize("name", ["secret_key", "celery_broker_url"])
def test_the_app_will_not_start_without_a_secret_file(config_module, secrets_directory, name):
    (secrets_directory / name).unlink()
    with pytest.raises(FileNotFoundError, match=name):
        importlib.reload(config_module)


def test_tag_comes_from_the_build_environment_and_never_from_git(config_module, monkeypatch):
    monkeypatch.setenv("COCO_ANNOTATOR_TAG", "v1.2.3")
    assert config_module.get_tag() == "v1.2.3"
    monkeypatch.delenv("COCO_ANNOTATOR_TAG")
    assert config_module.get_tag() == "unknown"
    assert not hasattr(config_module, "subprocess")


def test_ignored_directories_name_the_thumbnail_directory(config_module):
    assert ".thumbnail" in config_module.Config.IGNORE_DIRECTORIES


def test_gunicorn_takes_worker_connections_from_config(config_module):
    path = Path(__file__).resolve().parent.parent / "webserver" / "gunicorn_config.py"
    spec = importlib.util.spec_from_file_location("gunicorn_config", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.worker_connections == config_module.Config.WORKER_CONNECTIONS


@pytest.mark.parametrize("value, expected", [(None, False), ("false", False), ("true", True), ("1", True)])
def test_file_watcher_polls_only_when_asked(config_module, monkeypatch, value, expected):
    if value is None:
        monkeypatch.delenv("FILE_WATCHER_POLLING", raising=False)
    else:
        monkeypatch.setenv("FILE_WATCHER_POLLING", value)
    module = importlib.reload(config_module)
    assert module.Config.FILE_WATCHER_POLLING is expected
