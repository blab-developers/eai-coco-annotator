import io
import json
import os

import pytest
from PIL import Image

from config import Config
from database import DatasetModel, ImageModel
from webserver.api import images as images_api


class TestImage:

    def test_get_empty(self, client):
        response = client.get("/api/image/")
        data = json.loads(response.data)

        assert isinstance(data, dict)
        assert data['total'] == 0

    def test_post_no_data(self, client):
        response = client.post("/api/image/")
        assert response.status_code == 400

    @staticmethod
    def _png():
        picture = io.BytesIO()
        Image.new("RGB", (8, 6)).save(picture, "PNG")
        picture.seek(0)
        return picture

    @pytest.fixture
    def upload_dataset(self, tmp_path, monkeypatch):
        monkeypatch.setattr(Config, "DATASET_DIRECTORY", str(tmp_path) + "/")
        dataset = DatasetModel(name="upload-test").save()
        yield dataset
        ImageModel.objects(dataset_id=dataset.id).delete()
        dataset.delete()

    def test_post_images(self, client, upload_dataset, monkeypatch):
        """An uploaded image is written to its dataset's folder and queued for a thumbnail, which the watcher may not do."""
        queued = []
        monkeypatch.setattr(images_api, "generate_thumbnail", queued.append)

        response = client.post("/api/image/", data={"dataset_id": upload_dataset.id, "image": (self._png(), "upload.png")},
                               content_type="multipart/form-data")
        assert response.status_code == 200
        image = ImageModel.objects.get(id=json.loads(response.data))
        assert image.path == upload_dataset.directory + "upload.png"
        assert os.path.isfile(image.path)
        assert [queued_image.id for queued_image in queued] == [image.id]

    def test_post_images_traversal_stays_in_dataset(self, client, upload_dataset, tmp_path, monkeypatch):
        monkeypatch.setattr(images_api, "generate_thumbnail", lambda image: None)

        response = client.post("/api/image/",
                               data={"dataset_id": upload_dataset.id, "image": (self._png(), "../escape.png")},
                               content_type="multipart/form-data")
        assert response.status_code == 200
        image = ImageModel.objects.get(id=json.loads(response.data))
        assert image.path == upload_dataset.directory + "escape.png"
        assert not os.path.exists(os.path.join(str(tmp_path), "escape.png"))

    def test_post_images_empty_name(self, client, upload_dataset):
        response = client.post("/api/image/",
                               data={"dataset_id": upload_dataset.id, "image": (self._png(), "../")},
                               content_type="multipart/form-data")
        assert response.status_code == 400
        assert ImageModel.objects(dataset_id=upload_dataset.id).count() == 0

    def test_post_images_unknown_dataset(self, client):
        response = client.post("/api/image/", data={"dataset_id": 987654, "image": (self._png(), "x.png")},
                               content_type="multipart/form-data")
        assert response.status_code == 400
        assert json.loads(response.data)["message"] == "dataset does not exist"


class TestImageId:
    def test_get_invalid_id(self, client):
        response = client.get("/api/image/1000")
        assert response.status_code == 400

    def test_delete_invalid_id(self, client):
        response = client.delete("/api/image/1000")
        assert response.status_code == 400


class TestImageCoco:
    def test_get_invalid_id(self, client):
        response = client.get("/api/image/1000/coco")
        assert response.status_code == 400



