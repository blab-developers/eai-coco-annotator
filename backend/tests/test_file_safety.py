"""Files and their records stay whole: folders that share a name's start, files still being written, equal uploads."""

import io
import json
import os
import shutil
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from PIL import Image
from watchdog.events import DirDeletedEvent, FileDeletedEvent, FileMovedEvent

from config import Config
from database import DatasetModel, ImageModel
from webserver import app, watcher
from webserver.api import images as images_api
from workers.tasks import scan

SETTLE_SECONDS = 0.4


@pytest.fixture
def dataset(client, tmp_path, monkeypatch):
    # The watcher takes the dataset's name from the folder below "datasets"
    directory = tmp_path / "datasets"
    directory.mkdir()
    monkeypatch.setattr(Config, "DATASET_DIRECTORY", f"{directory}/")
    monkeypatch.setattr(Config, "FILE_SETTLE_SECONDS", SETTLE_SECONDS)
    monkeypatch.setattr(images_api, "generate_thumbnail", lambda image: None)
    monkeypatch.setattr(watcher, "generate_thumbnail", lambda image: None)
    ImageModel.objects.delete()
    DatasetModel.objects(name="safety").delete()
    dataset = DatasetModel(name="safety").save()
    yield dataset
    ImageModel.objects.delete()
    dataset.delete()


@pytest.fixture(params=[False, True], ids=["inotify", "polling"])
def watching(request, dataset, monkeypatch):
    monkeypatch.setattr(Config, "FILE_WATCHER_POLLING", request.param)
    observer, handler = watcher.run_watcher()
    yield handler
    observer.stop()
    observer.join()
    handler.stop()


def _picture(colour="red", size=(400, 300), kind="BMP"):
    """A BMP is uncompressed: long enough to write in parts, with its size in the first bytes."""
    data = io.BytesIO()
    Image.new("RGB", size, colour).save(data, kind)
    return data.getvalue()


def _register(dataset, relative):
    path = os.path.join(dataset.directory, relative)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as file:
        file.write(_picture(size=(8, 6)))
    return ImageModel.register(path, dataset.id)[0]


def _names():
    return sorted(os.path.relpath(image.path, Config.DATASET_DIRECTORY) for image in ImageModel.objects)


def _wait_for(condition):
    deadline = time.monotonic() + 6
    while not condition():
        assert time.monotonic() < deadline
        time.sleep(0.02)


def test_deleting_a_folder_keeps_the_records_of_folders_whose_names_start_alike(dataset):
    for relative in ("foo/a.bmp", "foo/deeper/b.bmp", "foobar/c.bmp", "foo.bmp"):
        _register(dataset, relative)
    shutil.rmtree(f"{dataset.directory}foo")

    handler = watcher.ImageFolderHandler()
    handler.dispatch(DirDeletedEvent(f"{dataset.directory}foo"))
    handler.stop()

    assert _names() == ["safety/foo.bmp", "safety/foobar/c.bmp"]


def test_listing_a_folder_leaves_out_folders_whose_names_start_alike(client, dataset):
    for relative in ("foo/a.bmp", "foobar/c.bmp"):
        _register(dataset, relative)

    response = client.get(f"/api/dataset/{dataset.id}/data?folder=foo&page=1&limit=10")

    assert [image["file_name"] for image in json.loads(response.data)["images"]] == ["a.bmp"]


def test_an_event_about_a_file_that_is_still_there_keeps_its_record(dataset):
    """Polling reports a file replaced by a rename as deleted, or as moved, although the path still has a file."""
    image = _register(dataset, "kept.bmp")
    handler = watcher.ImageFolderHandler()

    handler.dispatch(FileDeletedEvent(image.path))
    handler.dispatch(FileMovedEvent(image.path, f"{dataset.directory}other.bmp"))
    handler.stop()

    assert [(found.id, found.path) for found in ImageModel.objects] == [(image.id, image.path)]


def test_replacing_a_file_keeps_its_record(dataset, watching, tmp_path):
    image = _register(dataset, "replaced.bmp")
    time.sleep(1.5)  # a polling observer has to have seen the first file

    replacement = tmp_path / "replacement.bmp"
    replacement.write_bytes(_picture(size=(20, 10)))
    replacement.replace(image.path)

    _wait_for(lambda: ImageModel.objects.get(path=image.path).width == 20)
    assert [found.id for found in ImageModel.objects] == [image.id]


@pytest.mark.parametrize("preset_time", [False, True], ids=["", "copied-timestamp"])
def test_a_file_being_copied_in_is_registered_once_it_is_whole(dataset, watching, preset_time):
    data = _picture()
    path = f"{dataset.directory}copied.bmp"
    step = len(data) // 8 + 1

    with open(path, "wb", buffering=0) as file:
        for start in range(0, len(data), step):
            file.write(data[start:start + step])
            if preset_time:
                os.utime(path, (0, 0))
            time.sleep(SETTLE_SECONDS / 4)
            assert ImageModel.objects(path=path).count() == 0

    _wait_for(lambda: ImageModel.objects(path=path).count() == 1)
    image = ImageModel.objects.get(path=path)
    assert (image.width, image.height, image.file_size) == (400, 300, len(data))


def test_a_copy_that_stalls_is_read_again_when_it_resumes(dataset, watching):
    data = _picture("blue")
    path = f"{dataset.directory}stalled.bmp"

    with open(path, "wb", buffering=0) as file:
        file.write(data[:len(data) // 2])
        _wait_for(lambda: ImageModel.objects(path=path).count() == 1)
        image = ImageModel.objects.get(path=path)
        image.thumbnail()
        file.write(data[len(data) // 2:])

    _wait_for(lambda: ImageModel.objects.get(path=path).file_size == len(data))
    red, _, blue = ImageModel.objects.get(path=path).open_thumbnail().convert("RGB").getpixel((200, 10))
    assert blue > 200 and red < 60


def test_a_scan_leaves_a_file_that_is_still_growing(dataset, monkeypatch):
    class Socket:
        def emit(self, event, payload):
            pass

    monkeypatch.setattr(scan, "create_socket", Socket)
    monkeypatch.setattr(scan.thumbnail_generate_single_image, "delay", lambda image_id: None)
    data = _picture()
    for name in ("whole.bmp", "growing.bmp"):
        with open(f"{dataset.directory}{name}", "wb") as file:
            file.write(data if name == "whole.bmp" else data[:1000])

    def grow():
        with open(f"{dataset.directory}growing.bmp", "ab", buffering=0) as file:
            for _ in range(8):
                time.sleep(SETTLE_SECONDS / 4)
                file.write(b"0" * 100)

    writer = threading.Thread(target=grow)
    writer.start()
    task = scan.TaskModel(name="scan", dataset_id=dataset.id, group="test")
    task.save()
    scan.scan_dataset(task.id, dataset.id)
    writer.join()

    assert _names() == ["safety/whole.bmp"]


def test_two_uploads_of_one_name_at_once_keep_the_first(dataset, monkeypatch):
    both_encoded = threading.Barrier(2)
    save = Image.Image.save

    def save_and_wait(picture, target, *args, **kwargs):
        save(picture, target, *args, **kwargs)
        if str(target).startswith(dataset.directory):
            both_encoded.wait(timeout=5)

    contents = {colour: _picture(colour, kind="PNG") for colour in ("red", "blue")}
    monkeypatch.setattr(Image.Image, "save", save_and_wait)

    def upload(colour):
        response = app.test_client().post(
            "/api/image/", data={"dataset_id": dataset.id, "image": (io.BytesIO(contents[colour]), "same.png")},
            content_type="multipart/form-data")
        return colour, response.status_code, json.loads(response.data)

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = sorted(pool.map(upload, contents), key=lambda result: result[1])

    assert [status for _, status, _ in results] == [200, 400]
    assert results[1][2]["message"] == "file already exists"
    with Image.open(f"{dataset.directory}same.png") as kept:
        assert kept.convert("RGB").getpixel((0, 0)) == ((255, 0, 0) if results[0][0] == "red" else (0, 0, 255))
    assert [path.name for path in os.scandir(dataset.directory)] == ["same.png"]


def test_renaming_a_file_moves_its_record(dataset, watching):
    image = _register(dataset, "before.bmp")
    time.sleep(1.5)  # a polling observer has to have seen the first file

    Path(image.path).rename(f"{dataset.directory}after.bmp")

    _wait_for(lambda: _names() == ["safety/after.bmp"])
    assert [found.id for found in ImageModel.objects] == [image.id]
