docker build -f ./backend/Dockerfile . -t coco-annotator:python-env --no-cache
docker build . -t annotator_webclient_gpu --build-arg PYTHON_ENV_IMAGE=coco-annotator:python-env --no-cache
docker build -f ./backend/workers/Dockerfile . -t annotator_workers_gpu --build-arg PYTHON_ENV_IMAGE=coco-annotator:python-env --no-cache
