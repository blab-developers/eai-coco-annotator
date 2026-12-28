"""Everything the build and the tests fetch is pinned: images by digest, files and packages by hash."""

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
DOCKERFILES = sorted(path for depth in ("", "*/", "*/*/") for path in ROOT.glob(f"{depth}Dockerfile*")
                     if "node_modules" not in path.parts)
COMPOSE_FILES = sorted(ROOT.glob("docker-compose*.yml"))
# The image the Compose files build from this repository, so there is nothing to pin
BUILT_HERE = "coco-annotator"
APT_PACKAGES = {"curl"}

PINNED_IMAGE = re.compile(r"^[a-z0-9./_-]+:[\w.-]+@sha256:[0-9a-f]{64}$")
REQUIREMENT = re.compile(r"^(?P<name>[A-Za-z0-9._-]+)(?P<rest>.*)$")


def instructions(text):
    """The instructions of a Dockerfile, each on one line, without comments."""
    lines = [line for line in text.splitlines() if not line.lstrip().startswith("#")]
    return [line.strip() for line in "\n".join(lines).replace("\\\n", " ").splitlines() if line.strip()]


def unpinned_images(text):
    """The images a Dockerfile takes from a registry without a digest: in FROM and in COPY --from."""
    stages, unpinned = set(), []
    for line in instructions(text):
        words = line.split()
        if words[0].upper() == "FROM":
            image = next(word for word in words[1:] if not word.startswith("--"))
            if image not in stages and not PINNED_IMAGE.match(image):
                unpinned.append(image)
            if len(words) > 2 and words[-2].upper() == "AS":
                stages.add(words[-1])
        unpinned += [word.removeprefix("--from=") for word in words
                     if word.startswith("--from=") and word.removeprefix("--from=") not in stages
                     and not PINNED_IMAGE.match(word.removeprefix("--from="))]
    return unpinned


def unchecked_downloads(text):
    """The instructions that fetch something without a checksum to check it against."""
    unchecked = []
    for line in instructions(text):
        instruction = line.split()[0].upper()
        if instruction == "ADD" and "://" in line and "--checksum=sha256:" not in line:
            unchecked.append(line)
        if instruction == "RUN" and re.search(r"://|\b(curl|wget)\s+-|\|\s*(sh|bash)\b", line):
            unchecked.append(line)
    return unchecked


def unlocked_installs(text):
    """The package installs that could take something no lock file names."""
    unlocked = []
    for line in instructions(text):
        for command in re.split(r"&&|;", line.removeprefix("RUN ")):
            words = command.split()
            if re.search(r"\bpip3?\s+install\b", command):
                lock = words[words.index("-r") + 1] if "-r" in words else ""
                if not ({"--require-hashes", "--only-binary=:all:"} <= set(words) and lock.endswith(".lock")):
                    unlocked.append(command.strip())
            elif re.search(r"\byarn(\.cjs)?\s+(install|add|up)\b", command) and "--immutable" not in words:
                unlocked.append(command.strip())
            elif re.search(r"\bapt(-get)?\s+install\b", command):
                packages = {word for word in words[words.index("install") + 1:] if not word.startswith("-")}
                if "--no-install-recommends" not in words or not packages <= APT_PACKAGES:
                    unlocked.append(command.strip())
            elif re.search(r"\b(npm|apk|conda|gem|cargo|go)\s+(install|add|i)\b", command):
                unlocked.append(command.strip())
    return unlocked


def normalized(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def locked(name):
    """{package: (pinned version, number of hashes)} of a lock file."""
    packages = {}
    for line in instructions((ROOT / "backend" / name).read_text(encoding="utf-8")):
        found = REQUIREMENT.match(line)
        version = re.match(r"^(\[[^]]*\])?==([^ ;]+)", found["rest"])
        assert version, f"{name} does not pin {line.split()[0]} to one version"
        packages[normalized(found["name"])] = (version[2], line.count("--hash=sha256:"))
    return packages


def wanted(name):
    """The package names a loose requirements file asks for, with those of the files it includes."""
    names = set()
    for line in instructions((ROOT / "backend" / name).read_text(encoding="utf-8")):
        if line.startswith("-r "):
            names |= wanted(line.removeprefix("-r ").strip())
        else:
            names.add(normalized(REQUIREMENT.match(line)["name"]))
    return names


def test_the_files_to_guard_are_found():
    assert {path.relative_to(ROOT).as_posix() for path in DOCKERFILES} >= {
        "Dockerfile", "backend/tests/Dockerfile", "client/Dockerfile"}
    assert len(COMPOSE_FILES) == 3


@pytest.mark.parametrize("path", DOCKERFILES, ids=lambda path: path.relative_to(ROOT).as_posix())
def test_a_dockerfile_pins_everything_it_fetches(path):
    text = path.read_text(encoding="utf-8")

    assert unpinned_images(text) == []
    assert unchecked_downloads(text) == []
    assert unlocked_installs(text) == []


@pytest.mark.parametrize("path", COMPOSE_FILES, ids=lambda path: path.name)
def test_compose_images_are_pinned_by_digest(path):
    images = re.findall(r"^\s*image:\s*(\S+)", path.read_text(encoding="utf-8"), re.MULTILINE)

    assert images
    assert [image for image in images if image != BUILT_HERE and not PINNED_IMAGE.match(image)] == []


@pytest.mark.parametrize("loose, lock", [
    ("requirements.txt", "requirements.lock"),
    ("requirements-test.txt", "requirements-test.lock"),
    ("requirements-tools.txt", "requirements-tools.lock"),
])
def test_a_lock_pins_every_wanted_package_with_hashes(loose, lock):
    packages = locked(lock)

    assert wanted(loose) <= set(packages), f"run: sh refresh-locks.sh ({loose} asks for more than {lock} holds)"
    assert [name for name, (_, hashes) in packages.items() if hashes == 0] == []


def test_the_tests_run_with_the_runtime_versions_and_the_image_has_no_test_packages():
    runtime, tests = locked("requirements.lock"), locked("requirements-test.lock")

    assert {name: tests.get(name, ("",))[0] for name in runtime} == {name: runtime[name][0] for name in runtime}
    assert not {"pytest", "pytest-order", "uv"} & set(runtime)
    assert "-r requirements.lock" in (ROOT / "Dockerfile").read_text(encoding="utf-8")


def test_yarn_is_the_named_release_and_runs_no_package_scripts():
    release = json.loads((ROOT / "client" / "package.json").read_text(encoding="utf-8"))["packageManager"]
    version = release.removeprefix("yarn@")
    fetched = set()
    for path in (ROOT / "Dockerfile", ROOT / "client" / "Dockerfile"):
        fetched |= set(re.findall(r"--checksum=(sha256:[0-9a-f]{64})\s+\\?\s*(\S+yarn\.js)",
                                  path.read_text(encoding="utf-8")))

    assert len(fetched) == 1 and f"/{version}/" in next(iter(fetched))[1]
    assert "enableScripts: false" in (ROOT / "client" / ".yarnrc.yml").read_text(encoding="utf-8").splitlines()
    assert "checksum: " in (ROOT / "client" / "yarn.lock").read_text(encoding="utf-8")


@pytest.mark.parametrize("check, dockerfile", [
    (unpinned_images, "FROM python:3.12-slim"),
    (unpinned_images, "FROM python@sha256:" + "0" * 64),
    (unpinned_images, "COPY --from=nginx:latest /a /b"),
    (unchecked_downloads, "ADD https://example.org/tool /tool"),
    (unchecked_downloads, "RUN curl -fsSL https://example.org/install | sh"),
    (unlocked_installs, "RUN pip install --no-cache-dir -r requirements.txt"),
    (unlocked_installs, "RUN pip install --require-hashes -r requirements.lock"),
    (unlocked_installs, "RUN apt-get update && apt-get install -y curl"),
    (unlocked_installs, "RUN apt-get install -y --no-install-recommends curl git"),
    (unlocked_installs, "RUN node yarn.cjs install"),
])
def test_the_checks_catch_what_they_are_for(check, dockerfile):
    assert check(dockerfile)
