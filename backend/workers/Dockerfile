# The image built from backend/Dockerfile (python-env), e.g. --build-arg PYTHON_ENV_IMAGE=coco-annotator:python-env
ARG PYTHON_ENV_IMAGE

FROM ${PYTHON_ENV_IMAGE}

WORKDIR /workspace/

# Install python package dependices
COPY ./backend/ /workspace/

EXPOSE 5555
CMD celery -A workers worker -l info
