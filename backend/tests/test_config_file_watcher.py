import importlib
import sys

import pytest

import settings_values


@pytest.fixture
def config_module(tmp_path, monkeypatch):
    (tmp_path / "SECRET_KEY").write_text("test-key\n")
    (tmp_path / "CELERY_BROKER_URL").write_text("amqp://u:p@broker:5672//\n")
    monkeypatch.setattr(settings_values, "SECRETS_DIRECTORY", str(tmp_path))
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


def test_secrets_come_from_the_mounted_files(config_module):
    assert config_module.Config.SECRET_KEY == "test-key"
    assert config_module.Config.CELERY_BROKER_URL == "amqp://u:p@broker:5672//"
