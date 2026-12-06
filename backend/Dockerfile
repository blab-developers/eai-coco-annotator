# Backend environment docker image
FROM tensorflow/tensorflow:1.14.0-gpu-py3

# The base image ships NVIDIA apt sources whose signing key has since been rotated, so apt-get update fails on them.
# Nothing here installs from them: the CUDA runtime is already in the base image.
RUN rm -f /etc/apt/sources.list.d/cuda.list /etc/apt/sources.list.d/nvidia-ml.list && apt-get update
RUN apt-get install -y git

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
RUN git clone --single --depth 1 https://github.com/jsbroks/dextr-keras.git /tmp/dextr && \
    pip install --no-cache-dir --no-deps /tmp/dextr

RUN apt-get -y -o Dpkg::Options::="--force-confmiss" install --reinstall netbase
