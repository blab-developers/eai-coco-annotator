# One image for COCO Annotator. The webserver and the workers are the same image: the container command chooses the role
# (this CMD runs the webserver; the workers run `celery -A workers worker -l info`).

FROM tensorflow/tensorflow:1.14.0-gpu-py3 AS python-env

# The base image ships NVIDIA apt sources whose signing key has since been rotated, so apt-get update fails on them.
# Nothing here installs from them: the CUDA runtime is already in the base image.
RUN rm -f /etc/apt/sources.list.d/cuda.list /etc/apt/sources.list.d/nvidia-ml.list && apt-get update
# git for the DEXTR clone; libsm6, libice6, libxext6 and libxrender1 are the system libraries the opencv-python wheel links against.
RUN apt-get install -y --no-install-recommends git libsm6 libice6 libxext6 libxrender1

WORKDIR /workspace/

# Copy backend
COPY ./backend/requirements.txt /workspace/

# Install python package dependices
RUN pip install -r requirements.txt && \
    pip install gunicorn[eventlet]==19.9.0 && \
    pip install pycocotools

# Install maskrcnn
RUN git clone --single-branch --depth 1 https://github.com/matterport/Mask_RCNN.git /tmp/maskrcnn
#RUN cd /tmp/maskrcnn && pip install -r requirements.txt
RUN cd /tmp/maskrcnn && python3 setup.py install

# Install DEXTR
COPY ./backend/requirements-dextr.txt /workspace/
RUN pip install --no-cache-dir --no-deps -r requirements-dextr.txt

RUN apt-get -y -o Dpkg::Options::="--force-confmiss" install --reinstall netbase && rm -rf /var/lib/apt/lists/*

FROM node:10 AS build-stage

WORKDIR /workspace/
COPY ./client /workspace/client

RUN npm install -g @vue/cli@3.3.0
RUN npm install -g @vue/cli-service@3.3.0

COPY ./client/package* /workspace/

RUN npm install
ENV NODE_PATH=/workspace/node_modules

WORKDIR /workspace/client
RUN npm run build

FROM python-env

WORKDIR /workspace/
COPY ./backend/ /workspace/
COPY ./.git /workspace/.git
RUN python set_path.py

COPY --from=build-stage /workspace/client/dist /workspace/dist

# The release the image shows (config.get_tag): the fork commit, passed as --build-arg COCO_ANNOTATOR_TAG=<commit>.
ARG COCO_ANNOTATOR_TAG
ENV COCO_ANNOTATOR_TAG=$COCO_ANNOTATOR_TAG
ENV FLASK_ENV=production
ENV DEBUG=false

EXPOSE 5000 5555
CMD gunicorn -c webserver/gunicorn_config.py webserver:app --no-sendfile --timeout 180
