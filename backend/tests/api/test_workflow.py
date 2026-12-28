"""The annotate-and-export round trip against MongoDB, with the Celery tasks run in the test process."""

import io
import json
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

import workers
from config import Config
from database import AnnotationModel, CategoryModel, DatasetModel, ExportModel, ImageModel, TaskModel
from workers.tasks import data, scan

MODELS = (AnnotationModel, CategoryModel, DatasetModel, ExportModel, ImageModel, TaskModel)


class _Socket:
    def emit(self, event, payload):
        pass


@pytest.fixture
def datasets_directory(tmp_path, monkeypatch):
    monkeypatch.setattr(Config, "DATASET_DIRECTORY", str(tmp_path) + "/")
    monkeypatch.setattr(Config, "FILE_SETTLE_SECONDS", 0)
    monkeypatch.setitem(workers.celery.conf, "task_always_eager", True)
    monkeypatch.setitem(workers.celery.conf, "task_eager_propagates", True)
    for module in (data, scan):
        monkeypatch.setattr(module, "create_socket", _Socket)
    for model in MODELS:
        model.objects.delete()
    yield tmp_path
    for model in MODELS:
        model.objects.delete()


def _ok(response):
    assert response.status_code == 200, response.data
    return json.loads(response.data)


def test_annotate_export_and_import(client, datasets_directory):
    category = _ok(client.post("/api/category/", json={"name": "cat", "color": "#ff0000"}))
    dataset = _ok(client.post("/api/dataset/?name=cats", json={"categories": ["cat"]}))
    Image.new("RGB", (80, 60)).save(Path(dataset["directory"]) / "cat.png")

    _ok(client.get(f"/api/dataset/{dataset['id']}/scan"))
    listing = _ok(client.get(f"/api/dataset/{dataset['id']}/data?page=1&limit=10"))
    image_id = listing["images"][0]["id"]

    annotation = _ok(client.post("/api/annotation/", json={"image_id": image_id, "category_id": category["id"]}))
    # paper.js coordinates are relative to the centre of the image
    square = ["CompoundPath", {"children": [["Path", {"segments": [[-30, -10], [-10, -10], [-10, 10], [-30, 10]]}]]}]
    assert _ok(client.post("/api/annotator/data", json={
        "user": {},
        "image": {"id": image_id, "metadata": {}, "category_ids": [category["id"]]},
        "dataset": {"annotate_url": ""},
        "categories": [{"id": category["id"], "color": "#ff0000",
                        "annotations": [{"id": annotation["id"], "compoundPath": square, "metadata": {},
                                         "color": "#ff0000"}]}],
    }))["success"]

    saved = _ok(client.get(f"/api/annotator/data/{image_id}"))["categories"][0]["annotations"][0]
    assert saved["area"] == 400
    assert saved["bbox"] == [10, 20, 20, 20]

    thumbnail = client.get(f"/api/image/{image_id}?thumbnail=true")
    assert thumbnail.status_code == 200
    red, green, blue = np.array(Image.open(io.BytesIO(thumbnail.data)).convert("RGB"))[30, 20]
    assert red > 90 and green < 60 and blue < 60

    _ok(client.get(f"/api/dataset/{dataset['id']}/export?categories={category['id']}"))
    export = _ok(client.get(f"/api/dataset/{dataset['id']}/exports"))[0]
    download = client.get(f"/api/export/{export['id']}/download")
    assert download.status_code == 200
    assert "filename=cats-COCO-cat.json" in download.headers["Content-Disposition"]
    coco = json.loads(download.data)
    assert [found["segmentation"] for found in coco["annotations"]] == [saved["segmentation"]]
    assert _ok(client.get(f"/api/dataset/{dataset['id']}/coco"))["annotations"][0]["area"] == 400

    AnnotationModel.objects.delete()
    _ok(client.post(f"/api/dataset/{dataset['id']}/coco",
                    data={"coco": (io.BytesIO(download.data), "coco.json")}, content_type="multipart/form-data"))
    assert [found.area for found in AnnotationModel.objects] == [400]
    assert _ok(client.get(f"/api/dataset/{dataset['id']}/stats"))["total"]["Annotations"] == 1
    assert [task.completed for task in TaskModel.objects] == [True, True, True]
    assert _ok(client.get("/api/tasks/"))
    assert _ok(client.get("/api/undo/list/")) == []
    assert _ok(client.get("/api/category/data"))["categories"][0]["numberAnnotations"] == 1
    assert _ok(client.get("/api/dataset/data"))["datasets"][0]["numberImages"] == 1
