import pytest

from settings_values import read_secret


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
