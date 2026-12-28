"""A new file is seen by the upload, the file watcher and the worker at once: none of them may depend on winning."""

import io
import json
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from PIL import Image
from watchdog.events import FileCreatedEvent, FileMovedEvent

from config import Config
from database import DatasetModel, ImageModel
from webserver import watcher
from webserver.api import images as images_api


def _png(size=(8, 6)):
    picture = io.BytesIO()
    Image.new("RGB", size, "red").save(picture, "PNG")
    picture.seek(0)
    return picture


@pytest.fixture
def dataset(client, tmp_path, monkeypatch):
    # The watcher takes the dataset's name from the folder below "datasets"
    directory = tmp_path / "datasets"
    directory.mkdir()
    monkeypatch.setattr(Config, "DATASET_DIRECTORY", f"{directory}/")
    monkeypatch.setattr(Config, "FILE_SETTLE_SECONDS", 0.2)
    ImageModel.objects.delete()
    DatasetModel.objects(name="new-files").delete()
    dataset = DatasetModel(name="new-files").save()
    yield dataset
    ImageModel.objects.delete()
    dataset.delete()


@pytest.fixture
def no_worker(monkeypatch):
    """A Celery worker that has not reached the thumbnail task yet."""
    queued = []
    monkeypatch.setattr(images_api, "generate_thumbnail", queued.append)
    monkeypatch.setattr(watcher, "generate_thumbnail", queued.append)
    return queued


def _upload(client, dataset, name):
    response = client.post("/api/image/", data={"dataset_id": dataset.id, "image": (_png(), name)},
                           content_type="multipart/form-data")
    assert response.status_code == 200, response.data
    return json.loads(response.data)


def _thumbnail(client, image_id):
    response = client.get(f"/api/image/{image_id}?thumbnail=true")
    assert response.status_code == 200
    return Image.open(io.BytesIO(response.data))


def _wait_for(condition):
    deadline = time.monotonic() + 5
    while not condition():
        assert time.monotonic() < deadline
        time.sleep(0.02)


def test_the_thumbnail_is_there_before_a_worker_has_drawn_it(client, dataset, no_worker, tmp_path):
    image_id = _upload(client, dataset, "new.png")

    assert _thumbnail(client, image_id).size == (8, 6)

    image = ImageModel.objects.get(id=image_id)
    assert image.regenerate_thumbnail is False
    assert [found.name for found in image.thumbnail_path().parent.iterdir()] == ["new.png"]


def test_a_flagged_thumbnail_is_drawn_again(client, dataset, no_worker):
    image_id = _upload(client, dataset, "changed.png")
    _thumbnail(client, image_id)
    image = ImageModel.objects.get(id=image_id)
    Image.new("RGB", (8, 6), "blue").save(image.path)

    image.flag_thumbnail()

    red, _, blue = _thumbnail(client, image_id).getpixel((4, 3))
    assert blue > 200 and red < 60


def test_a_failed_drawing_leaves_the_thumbnail_flagged(dataset, monkeypatch):
    path = f"{dataset.directory}broken.png"
    Image.new("RGB", (8, 6)).save(path)
    image, _ = ImageModel.register(path, dataset.id)

    def fail(self):
        raise OSError("disk")

    monkeypatch.setattr(ImageModel, "generate_thumbnail", fail)
    with pytest.raises(OSError):
        image.thumbnail()

    assert ImageModel.objects.get(id=image.id).regenerate_thumbnail is True
    assert list(image.thumbnail_path().parent.iterdir()) == []


def test_registering_a_path_that_another_process_registers_meanwhile(dataset, monkeypatch):
    path = f"{dataset.directory}raced.png"
    Image.new("RGB", (8, 6)).save(path)
    create_from_path = ImageModel.create_from_path
    winner = []

    def create_after_the_other_process(path, dataset_id=None):
        winner.append(create_from_path(path, dataset_id).save())
        return create_from_path(path, dataset_id)

    monkeypatch.setattr(ImageModel, "create_from_path", create_after_the_other_process)
    image, created = ImageModel.register(path, dataset.id)

    assert (image.id, created) == (winner[0].id, False)
    assert ImageModel.objects(path=path).count() == 1


def test_concurrent_registrations_make_one_record(dataset):
    path = f"{dataset.directory}shared.png"
    Image.new("RGB", (8, 6)).save(path)

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda _: ImageModel.register(path, dataset.id), range(16)))

    assert len({image.id for image, _ in results}) == 1
    assert sum(created for _, created in results) == 1


def test_a_repeated_event_is_harmless(dataset, no_worker):
    path = f"{dataset.directory}twice.png"
    Image.new("RGB", (8, 6)).save(path)
    handler = watcher.ImageFolderHandler()

    handler.dispatch(FileCreatedEvent(path))
    handler.dispatch(FileCreatedEvent(path))
    handler.dispatch(FileMovedEvent(f"{dataset.directory}.upload-0.part", path))
    _wait_for(lambda: no_worker)
    handler.stop()

    assert [image.id for image in no_worker] == [ImageModel.objects.get(path=path).id]


@pytest.mark.parametrize("polling", [False, True])
def test_the_watcher_survives_a_file_it_cannot_read(client, dataset, no_worker, monkeypatch, caplog, polling):
    monkeypatch.setattr(Config, "FILE_WATCHER_POLLING", polling)
    observer, handler = watcher.run_watcher()
    try:
        broken = f"{dataset.directory}broken.png"
        with open(broken, "wb") as file:
            file.write(b"not a picture")
        _wait_for(lambda: "Could not handle" in caplog.text)

        Image.new("RGB", (8, 6)).save(f"{dataset.directory}after.png")
        _wait_for(lambda: ImageModel.objects(path=f"{dataset.directory}after.png").count() == 1)

        assert all(emitter.is_alive() for emitter in observer.emitters)
        assert observer.is_alive()
    finally:
        observer.stop()
        observer.join()
        handler.stop()


@pytest.mark.parametrize("polling", [False, True])
def test_uploading_while_the_watcher_runs(client, dataset, no_worker, monkeypatch, caplog, polling):
    monkeypatch.setattr(Config, "FILE_WATCHER_POLLING", polling)
    observer, handler = watcher.run_watcher()
    try:
        uploaded = [_upload(client, dataset, f"{number}.png") for number in range(10)]
        # A file copied in afterwards shows that the watcher has worked through the uploads' events
        Image.new("RGB", (8, 6)).save(f"{dataset.directory}last.png")
        _wait_for(lambda: ImageModel.objects(path=f"{dataset.directory}last.png").count() == 1)

        assert observer.is_alive()
        assert "Could not handle" not in caplog.text
        assert sorted(image.id for image in ImageModel.objects(path__ne=f"{dataset.directory}last.png")) == uploaded
    finally:
        observer.stop()
        observer.join()
        handler.stop()
