from threading import Thread

import workers
from workers.tasks import export_annotations


def test_tasks_use_the_configured_app_from_any_thread():
    seen = []
    thread = Thread(target=lambda: seen.append(export_annotations.app.conf.broker_url))
    thread.start()
    thread.join()

    assert seen == [workers.celery.conf.broker_url]
