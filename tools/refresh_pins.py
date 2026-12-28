"""Move every `name:tag@sha256:...` image reference to the digest its tag names now on Docker Hub.

Run by refresh-locks.sh, inside the pinned Python image.
"""

import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ("Dockerfile", "backend/tests/Dockerfile", "client/Dockerfile", "docker-compose.yml",
         "docker-compose.build.yml", "docker-compose.dev.yml")
REFERENCE = re.compile(r"(?P<name>[a-z0-9/_-]+):(?P<tag>[\w.-]+)@sha256:[0-9a-f]{64}")
# The multi-platform index, so that one pin serves every architecture
ACCEPT = "application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json"


def current_digest(name, tag):
    repository = name if "/" in name else f"library/{name}"
    token_url = f"https://auth.docker.io/token?service=registry.docker.io&scope=repository:{repository}:pull"
    with urllib.request.urlopen(token_url, timeout=30) as response:
        token = json.load(response)["token"]
    request = urllib.request.Request(f"https://registry-1.docker.io/v2/{repository}/manifests/{tag}", method="HEAD",
                                     headers={"Authorization": f"Bearer {token}", "Accept": ACCEPT})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.headers["Docker-Content-Digest"]


def main():
    digests = {}
    for path in (ROOT / name for name in FILES):
        def pinned(found):
            image = (found["name"], found["tag"])
            if image not in digests:
                digests[image] = current_digest(*image)
            return f"{found['name']}:{found['tag']}@{digests[image]}"

        text = path.read_bytes().decode("utf-8")
        path.write_bytes(REFERENCE.sub(pinned, text).encode("utf-8"))

    for (name, tag), digest in sorted(digests.items()):
        print(f"{name}:{tag} {digest}")


if __name__ == "__main__":
    main()
