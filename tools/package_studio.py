"""Build release ZIPs. Use --windows to also bundle the pinned x64 runtimes."""

import argparse
import hashlib
import io
import json
import re
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
DRIVER = Path("node_modules/playwright-core")
CACHE = ROOT / ".local/runtimes"
RUNTIME = (
    "LICENSE",
    "CHANGELOG.md",
    "package.json",
    "package-lock.json",
    "studio.py",
    "verify.py",
    "start-studio.cmd",
    "studio/__init__.py",
    "studio/catalog.py",
    "studio/assist.py",
    "studio/engine.py",
    "studio/store.py",
    "studio/runner.cjs",
    "studio/providers.py",
    "studio/privacy.py",
    "studio/workflow.py",
    "studio/jobs.py",
    "studio/upgrade.py",
    "studio/static/updates.js",
    "studio/static/auto.js",
    "studio/templates/page.html",
    "studio/static/index.html",
    "studio/static/style.css",
    "studio/static/app.js",
    "docs/index.html",
)


def release_version(tag=None):
    pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    locked = json.loads((ROOT / "package-lock.json").read_text(encoding="utf-8"))
    version = pkg["version"]
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version):
        raise SystemExit("Expected a stable MAJOR.MINOR.PATCH version.")
    if tag and tag != "v" + version:
        raise SystemExit(f"Expected tag v{version}, got {tag}.")
    if not version == locked["version"] == locked["packages"][""]["version"]:
        raise SystemExit("Update package.json and the lockfile together.")
    history = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    heading = next((s for s in history.splitlines() if s.startswith("## ")), "")
    if not heading.startswith("## " + version + " "):
        raise SystemExit(f"First changelog entry must match {version}.")
    driver_version = locked["packages"][DRIVER.as_posix()]["version"]
    if pkg["dependencies"]["playwright-core"] != driver_version:
        raise SystemExit(
            "Pin the driver version in package.json and package-lock.json."
        )
    return version, driver_version


def artifact(meta):
    """A corrupted cache or changed upstream artifact must never be redistributed."""
    url = meta["url"]
    target = CACHE / url.rsplit("/", 1)[-1]
    if target.is_file():
        raw = target.read_bytes()
    else:
        print(f"Fetching {url}", flush=True)
        with urlopen(url, timeout=120) as response:
            raw = response.read()
    if hashlib.sha256(raw).hexdigest() != meta["sha256"]:
        raise SystemExit(
            f"SHA-256 mismatch for {target.name}. Check the official distribution."
        )
    if not target.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    return io.BytesIO(raw)


def windows_files(lock):
    entries = {}
    with ZipFile(artifact(lock["python"])) as python:
        for name in python.namelist():
            if "/" in name or "\\" in name:
                raise SystemExit("Unexpected layout in embedded CPython.")
            raw = python.read(name)
            if name.endswith("._pth"):
                # Keep isolated imports. Only add the directory that holds studio.py.
                raw += b"\r\n..\\..\r\n"
            entries["runtime/python/" + name] = raw
    entries["runtime/python/GAPTRAIL.txt"] = (
        b"GapTrail adds the application root to the embedded Python ._pth file.\r\n"
        b"Python binaries are unchanged. See LICENSE.txt for terms.\r\n"
    )
    with ZipFile(artifact(lock["node"])) as node:
        prefix = "node-v" + lock["node"]["version"] + "-win-x64/"
        for name in ("node.exe", "LICENSE"):
            entries["runtime/node/" + name] = node.read(prefix + name)
    entries["runtime/sources.json"] = (json.dumps(lock, indent=2) + "\n").encode()
    return entries


def common_files(expected):
    driver = ROOT / DRIVER
    if not all(
        (driver / f).is_file()
        for f in ("package.json", "LICENSE", "NOTICE", "ThirdPartyNotices.txt")
    ):
        raise SystemExit("Run npm ci --ignore-scripts before packaging.")
    if (
        json.loads((driver / "package.json").read_text(encoding="utf-8"))["version"]
        != expected
    ):
        raise SystemExit(
            "Playwright version mismatch. Reinstall from package-lock.json."
        )
    files = {name: (ROOT / name).read_bytes() for name in RUNTIME}
    files["START-HERE.md"] = (ROOT / "docs/start.md").read_bytes()
    files["start-studio.cmd"] = (
        files["start-studio.cmd"].replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    )
    for path in driver.rglob("*"):
        if path.is_symlink():
            raise SystemExit(f"Unexpected symbolic link in driver installation: {path}")
        if path.is_file():
            files[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    return files


def write_zip(name, files, metadata):
    path = DIST / (name + ".zip")
    data = files | {"release.json": (json.dumps(metadata, indent=2) + "\n").encode()}
    with ZipFile(path, "w") as z:
        for rel, raw in sorted(data.items()):
            info = ZipInfo(
                f"{name}-v{metadata['version']}/{rel}", (2026, 1, 1, 0, 0, 0)
            )
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, raw, compress_type=ZIP_DEFLATED, compresslevel=6)
    return path


def build(windows=False, tag=None):
    version, driver = release_version(tag)
    files = common_files(driver)
    meta = {
        "version": version,
        "tag": "v" + version,
        "playwright-core": driver,
        "platform": "standard",
    }
    extra = {}
    if windows:
        lock = json.loads(
            (ROOT / "tools/windows-runtimes.json").read_text(encoding="utf-8")
        )
        extra = windows_files(lock)
        win_meta = meta | {
            "platform": "windows-x64",
            "python": lock["python"]["version"],
            "node": lock["node"]["version"],
        }
    DIST.mkdir(exist_ok=True)
    artifacts = [write_zip("GapTrail-Studio", files, meta)]
    if windows:
        artifacts.append(
            write_zip("GapTrail-Studio-Windows-x64", files | extra, win_meta)
        )
    research = DIST / "GapTrail.html"
    research.write_bytes(files["docs/index.html"])
    artifacts.append(research)
    checksums = "".join(
        f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}\n" for f in artifacts
    )
    (DIST / "SHA256SUMS.txt").write_text(checksums, encoding="ascii", newline="\n")
    print(checksums, end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--windows",
        action="store_true",
        help="Add a self-contained Windows x64 runtime.",
    )
    parser.add_argument("--tag", help="Require an exact release tag, e.g. v0.3.0.")
    args = parser.parse_args()
    build(args.windows, args.tag)
