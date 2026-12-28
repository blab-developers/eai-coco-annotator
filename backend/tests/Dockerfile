# The backend tests: the whole repository (the supply-chain test reads the Dockerfiles and Compose files), with the
# test lock. Build from the repository root; the tests need a MongoDB reachable as "database".

FROM python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76

COPY . /repo/

WORKDIR /repo/backend/

RUN pip install --no-cache-dir --require-hashes --only-binary=:all: -r requirements-test.lock

ENV LOGIN_DISABLED=true
CMD pytest
