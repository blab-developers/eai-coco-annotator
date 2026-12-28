#!/bin/sh
# Bring every pin to the latest release: the image digests, then the three hash locks in backend/.
# Needs only podman (or CONTAINER=docker). Review the diff, run the tests, then commit.
#
#   sh refresh-locks.sh
set -eu
export MSYS_NO_PATHCONV=1
cd "$(dirname "$0")"
root=$(pwd -W 2>/dev/null || pwd)
image=$(sed -n 's/^FROM \(python:[^ ]*\) .*/\1/p' Dockerfile)

"${CONTAINER:-podman}" run --rm -v "$root:/repo" -w /repo "$image" sh -ec '
    python tools/refresh_pins.py
    pip install --no-cache-dir --require-hashes --only-binary=:all: -r backend/requirements-tools.lock
    cd backend
    lock() {
        uv pip compile --no-config --universal --python-version 3.12 --generate-hashes --upgrade --only-binary :all: \
            --custom-compile-command "sh refresh-locks.sh" --quiet "$@"
    }
    lock requirements.txt -o requirements.lock
    lock requirements-test.txt -c requirements.lock -o requirements-test.lock
    lock requirements-tools.txt -o requirements-tools.lock
'
