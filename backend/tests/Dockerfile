FROM python:3.12-slim

WORKDIR /workspace/

# Install python package dependices
COPY ./backend/ /workspace/
RUN pip install --no-cache-dir -r requirements.txt

ENV LOGIN_DISABLED=true
CMD pytest
