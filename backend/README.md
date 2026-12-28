# COCO Annotator Backend

## Web Server

## Workers

## Database

## Config

## Dependencies

Everything the build fetches is pinned: base and service images by `tag@sha256` digest, the Yarn release by checksum,
Python packages by the hashes in a lock file, client packages by `client/yarn.lock`. `tests/test_supply_chain.py`
fails when something is not.

| Input (loose, edit this) | Lock (generated, never edit) | Installed in |
| ------------------------ | ---------------------------- | ------------ |
| `requirements.txt` | `requirements.lock` | the image |
| `requirements-test.txt` | `requirements-test.lock` | the test image (`tests/Dockerfile`) |
| `requirements-tools.txt` | `requirements-tools.lock` | the container that refreshes the locks |

One command, from the repository root, moves the image digests and all three locks to the latest releases. It needs
only Podman (`CONTAINER=docker` for Docker):

```sh
sh refresh-locks.sh
```

Then review the diff, run the tests, scan and commit:

```sh
docker build -f backend/tests/Dockerfile -t coco-annotator-test .
```

Not covered by that command: client packages (`yarn up` in `client/`, then commit `yarn.lock`) and the Yarn release
itself (`packageManager` in `client/package.json`, with the matching URL and checksum in both Dockerfiles).
