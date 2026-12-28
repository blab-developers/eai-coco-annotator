from database import (
    ImageModel,
    TaskModel,
    DatasetModel
)

from celery import shared_task
from config import Config
from ..socket_emitter import create_socket
from .thumbnails import thumbnail_generate_single_image

import os
import time


@shared_task
def scan_dataset(task_id, dataset_id):

    task = TaskModel.objects.get(id=task_id)
    dataset = DatasetModel.objects.get(id=dataset_id)

    task.update(status="PROGRESS")
    socket = create_socket()
    
    directory = dataset.directory
    toplevel = list(os.listdir(directory))
    task.info(f"Scanning {directory}")

    # path -> file signature, for the files without a record
    found = {}
    for root, dirs, files in os.walk(directory):

        dirs[:] = [name for name in dirs if name not in Config.IGNORE_DIRECTORIES]

        try:
            youarehere = toplevel.index(root.split('/')[-1])
            progress = int(((youarehere)/len(toplevel))*100)
            task.set_progress(progress, socket=socket)
        except:
            pass

        if root.split('/')[-1].startswith('.'):
            continue
        
        for file in files:
            path = os.path.join(root, file)

            if path.endswith(ImageModel.PATTERN) and ImageModel.objects(path=path).first() is None:
                found[path] = ImageModel.file_signature(path)

    # A file that changes while we wait is still being written
    if found:
        time.sleep(Config.FILE_SETTLE_SECONDS)

    count = 0
    for path, signature in found.items():
        if ImageModel.file_signature(path) != signature:
            task.warning(f"Still being written, left for the next scan: {path}")
            continue

        try:
            _, created = ImageModel.register(path, dataset.id)
        except Exception as error:
            task.warning(f"Could not read {path}: {error}")
            continue

        if created:
            count += 1
            task.info(f"New file found: {path}")

    [thumbnail_generate_single_image.delay(image.id) for image in ImageModel.objects(regenerate_thumbnail=True).all()]

    task.info(f"Created {count} new image(s)")
    task.set_progress(100, socket=socket)


__all__ = ["scan_dataset"]