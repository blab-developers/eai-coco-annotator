# One image for COCO Annotator. The webserver and the workers are the same image: the container command chooses the role
# (this CMD runs the webserver; the workers run `celery -A workers worker -l info`).

FROM python:3.12-slim AS python-env

# curl is what the deployment's health check runs
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace/

COPY ./backend/requirements.txt /workspace/
RUN pip install --no-cache-dir -r requirements.txt

FROM node:26-slim AS build-stage

# Node 26 ships without Corepack, so fetch the Yarn release that client/package.json names, checked by digest.
ADD --checksum=sha256:070ffef2a2b6877cd871864c16e29e8dd64a1a69cb493aaf4836c9d53c143163 \
    https://repo.yarnpkg.com/4.19.0/packages/yarnpkg-cli/bin/yarn.js /usr/local/lib/yarn.cjs

WORKDIR /workspace/client/
COPY ./client/package.json ./client/yarn.lock ./client/.yarnrc.yml ./
RUN node /usr/local/lib/yarn.cjs install --immutable

# Named paths only, so a node_modules or dist in the working tree never enters the image.
COPY ./client/index.html ./client/vite.config.js ./
COPY ./client/public ./public
COPY ./client/src ./src
RUN node /usr/local/lib/yarn.cjs build

FROM python-env

WORKDIR /workspace/
COPY ./backend/ /workspace/

COPY --from=build-stage /workspace/client/dist /workspace/dist

# The release the image shows (config.get_tag): the fork commit, passed as --build-arg COCO_ANNOTATOR_TAG=<commit>.
ARG COCO_ANNOTATOR_TAG
ENV COCO_ANNOTATOR_TAG=$COCO_ANNOTATOR_TAG
ENV FLASK_ENV=production
ENV DEBUG=false

EXPOSE 5000 5555
CMD gunicorn -c webserver/gunicorn_config.py webserver:app --no-sendfile --timeout 180
