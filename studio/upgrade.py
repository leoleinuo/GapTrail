"""User-initiated, side-by-side updates for packaged GapTrail Studio.

Trust the official GitHub release over HTTPS. Never take download URLs, local
paths, commands, or expected digests from a browser request.
"""

from __future__ import annotations

import hashlib
import json
import os
import queue
import re
import secrets
import shutil
import sqlite3
import stat
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
from contextlib import closing, contextmanager
from dataclasses import dataclass
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from . import ROOT, VERSION
from . import engine as e

REPO = "leoleinuo/GapTrail"
API = f"https://api.github.com/repos/{REPO}/releases/latest"
RELEASES = f"https://github.com/{REPO}/releases"
PACKAGES = {"windows-x64": "GapTrail-Studio-Windows-x64", "standard": "GapTrail-Studio"}
MARKER = "gaptrail-next.json"
MAX_ZIP = 240 * 1024 * 1024
MAX_FILES = 6000
MAX_EXTRACTED = 650 * 1024 * 1024
ACTIVE = {"downloading", "verifying", "extracting", "copying", "starting", "ready"}


class UpdateError(Exception):
    """A stable, non-sensitive error code for the client."""


def ensure(ok, reason="invalid_release"):
    if not ok:
        raise UpdateError(reason)


def numbers(version):
    ensure(
        isinstance(version, str)
        and re.fullmatch(
            r"(?:0|[1-9]\d{0,7})(?:\.(?:0|[1-9]\d{0,7})){2}", version, re.ASCII
        )
    )
    return tuple(map(int, version.split(".")))


class GitHubRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        dest = urlsplit(newurl)
        ensure(
            dest.scheme == "https"
            and dest.netloc
            in (
                "github.com",
                "release-assets.githubusercontent.com",
                "objects.githubusercontent.com",
                "github-releases.githubusercontent.com",
            ),
            "origin",
        )
        if dest.netloc == "github.com":
            ensure(dest.path.startswith("/" + REPO + "/releases/"), "origin")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def request(url, timeout=22):
    headers = {
        "User-Agent": "GapTrail-Studio-Updater",
        "Accept": "application/vnd.github+json"
        if url == API
        else "application/octet-stream",
    }
    try:
        return build_opener(ProxyHandler({}), GitHubRedirects()).open(
            Request(url, headers=headers), timeout=timeout
        )
    except HTTPError as exc:
        raise UpdateError("rate" if exc.code in (403, 429) else "network") from exc
    except (OSError, HTTPException) as exc:
        raise UpdateError("network") from exc


@dataclass(frozen=True)
class Release:
    version: str
    platform: str
    size: int
    sha: str
    title: str

    @property
    def tag(self):
        return "v" + self.version

    @property
    def filename(self):
        return PACKAGES[self.platform] + ".zip"

    @property
    def url(self):
        return RELEASES + "/download/" + self.tag + "/" + self.filename


def parse_release(doc, platform):
    ensure(
        isinstance(doc, dict)
        and doc.get("draft") is False
        and doc.get("prerelease") is False
    )
    tag = doc.get("tag_name")
    ensure(isinstance(tag, str) and tag.startswith("v"))
    numbers(tag[1:])
    ensure(platform in PACKAGES)
    name = PACKAGES[platform] + ".zip"
    assets = doc.get("assets")
    ensure(isinstance(assets, list))
    matches = [a for a in assets if isinstance(a, dict) and a.get("name") == name]
    ensure(len(matches) == 1, "package")
    asset = matches[0]
    size = asset.get("size")
    digest = asset.get("digest")
    ensure(
        asset.get("state") == "uploaded" and type(size) is int and 0 < size <= MAX_ZIP,
        "package",
    )
    ensure(
        isinstance(digest, str) and re.fullmatch(r"sha256:[a-f0-9]{64}", digest),
        "integrity",
    )
    info = Release(
        tag[1:], platform, size, digest[7:], str(doc.get("name") or tag)[:160]
    )
    ensure(asset.get("browser_download_url") == info.url, "origin")
    return info


def latest(platform):
    with request(API, 12) as response:
        raw = response.read(1_000_001)
    ensure(len(raw) <= 1_000_000)
    return parse_release(json.loads(raw), platform)


def metadata(root):
    try:
        manifest = json.loads((root / "release.json").read_text(encoding="utf8"))
        package = json.loads((root / "package.json").read_text(encoding="utf8"))
        version = manifest["version"]
        numbers(version)
        platform = manifest["platform"]
        ensure(
            platform in PACKAGES
            and package["version"] == version
            and manifest["tag"] == "v" + version
        )
        ensure(
            (root / "studio.py").is_file()
            and (root / "studio/static/index.html").is_file()
        )
        if platform == "windows-x64":
            ensure(
                (root / "runtime/python/python.exe").is_file()
                and (root / "runtime/node/node.exe").is_file()
            )
        return version, platform
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise UpdateError("package") from exc


def download_folder(root):
    # Private local preference. Neither the setting nor its value goes to GitHub.
    option = root / ".gaptrail" / "update-settings.json"
    if option.is_file():
        try:
            folder = Path(
                json.loads(option.read_text(encoding="utf-8-sig"))["downloads"]
            )
            ensure(folder.is_absolute() and folder.is_dir(), "storage")
            return folder
        except (KeyError, OSError, ValueError, TypeError) as exc:
            raise UpdateError("storage") from exc
    default = Path.home() / "Downloads"
    return default if default.is_dir() else root.parent


def digest_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for data in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(data)
    return digest.hexdigest()


def fetch(info, folder, progress):
    path = folder / (PACKAGES[info.platform] + "-" + info.tag + ".zip")
    if path.exists():
        ensure(
            not path.is_symlink()
            and path.is_file()
            and path.stat().st_size == info.size
            and digest_file(path) == info.sha,
            "cache",
        )
        progress("verifying", info.size)
        return path
    with tempfile.TemporaryDirectory(dir=folder, prefix=".gaptrail-download-") as tmp:
        part = Path(tmp) / "package.part"
        received = 0
        try:
            with request(info.url, 60) as response, part.open("xb") as output:
                while chunk := response.read(256 * 1024):
                    received += len(chunk)
                    ensure(received <= info.size, "integrity")
                    output.write(chunk)
                    progress("downloading", received)
        except (TimeoutError, HTTPException, ConnectionError) as exc:
            raise UpdateError("network") from exc
        progress("verifying", received)
        ensure(received == info.size and digest_file(part) == info.sha, "integrity")
        # Exclusive creation keeps an existing user download intact, even on a race.
        with path.open("xb") as target:
            try:
                with part.open("rb") as src:
                    shutil.copyfileobj(src, target)
            except BaseException:
                target.close()
                path.unlink(missing_ok=True)
                raise
    return path


def unpack(archive, stage, info):
    prefix = PACKAGES[info.platform] + "-" + info.tag + "/"
    seen = set()
    with archive.open("rb") as src:
        # Recheck the actual descriptor being extracted, including cached files.
        check = hashlib.sha256()
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            check.update(chunk)
        ensure(check.hexdigest() == info.sha, "integrity")
        with zipfile.ZipFile(src) as package:
            entries = package.infolist()
            ensure(
                0 < len(entries) <= MAX_FILES
                and sum(m.file_size for m in entries) <= MAX_EXTRACTED,
                "package",
            )
            for entry in entries:
                name = entry.filename
                ensure(
                    name.startswith(prefix)
                    and "\\" not in name
                    and ":" not in name
                    and "\x00" not in entry.orig_filename,
                    "package",
                )
                parts = name[len(prefix) :].split("/")
                ensure(
                    all(
                        p
                        and p not in (".", "..")
                        and p.rstrip(" .") == p
                        and not re.fullmatch(
                            r"(?i)(con|nul|prn|aux|lpt\d|com\d)(\..*)?", p
                        )
                        for p in parts
                    ),
                    "package",
                )
                ensure(
                    not any(
                        p.casefold()
                        in (
                            ".gaptrail",
                            ".git",
                            MARKER,
                            "local-runtime.json",
                            "update-settings.json",
                        )
                        for p in parts
                    ),
                    "package",
                )
                mode = stat.S_IFMT(entry.external_attr >> 16)
                ensure(
                    mode in (0, stat.S_IFREG)
                    and not entry.is_dir()
                    and name.casefold() not in seen,
                    "package",
                )
                seen.add(name.casefold())
                target = stage.joinpath(*parts)
                ensure(target.resolve().is_relative_to(stage.resolve()), "package")
                target.parent.mkdir(parents=True, exist_ok=True)
                with package.open(entry) as source, target.open("xb") as out:
                    shutil.copyfileobj(source, out)
    ensure(metadata(stage) == (info.version, info.platform), "package")
    for required in (
        "studio/upgrade.py",
        "start-studio.cmd",
        "studio/runner.cjs",
        "node_modules/playwright-core/package.json",
    ):
        ensure((stage / required).is_file(), "package")


def snapshot(source, target):
    """SQLite online backup includes committed WAL pages. Keep secrets on this machine."""
    ensure(source.is_file() and not source.is_symlink(), "backup")
    target.mkdir(mode=0o700)
    with (
        closing(
            sqlite3.connect(source.as_uri() + "?mode=ro", uri=True, timeout=5)
        ) as before,
        closing(sqlite3.connect(target / "studio.sqlite3")) as after,
    ):
        before.backup(after)
        ensure(after.execute("PRAGMA integrity_check").fetchone() == ("ok",), "backup")
    for name in ("local-runtime.json", "update-settings.json"):
        path = source.parent / name
        if path.exists():
            ensure(path.is_file() and not path.is_symlink(), "backup")
            shutil.copy2(path, target / name)


def destination(root, platform, version):
    numbers(version)
    tag = "v" + version
    return root.parent / (
        tag
        if re.fullmatch(r"v\d+\.\d+\.\d+", root.name)
        else PACKAGES[platform] + "-" + tag
    )


def next_install(root):
    """Resolve a strictly increasing chain of version numbers, never a supplied path."""
    original = root
    for _ in range(128):
        pointer = root / MARKER
        if not pointer.is_file():
            break
        try:
            old, platform = metadata(root)
            version = json.loads(pointer.read_text(encoding="utf8"))["version"]
            ensure(numbers(version) > numbers(old))
            candidate = destination(root, platform, version)
            ensure(
                candidate.resolve().parent == original.parent
                and not candidate.is_symlink()
            )
            ensure(metadata(candidate) == (version, platform))
            ensure((candidate / ".gaptrail/studio.sqlite3").is_file())
            root = candidate
        except (KeyError, OSError, TypeError, ValueError, UpdateError):
            break
    return root


def command(root):
    _, platform = metadata(root)
    python = (
        root / "runtime/python/python.exe"
        if platform == "windows-x64"
        else Path(sys.executable)
    )
    return [str(python), "-X", "utf8", "-u", str(root / "studio.py")]


def start_updated(root, info):
    """Do not switch the launcher until the new local service answers a health check."""
    child = subprocess.Popen(
        [*command(root), "--no-open"],
        cwd=root,
        stdout=subprocess.PIPE,
        encoding="utf8",
        errors="replace",
        env={k: v for k, v in os.environ.items() if k != "GAPTRAIL_HOME"},
    )
    output = queue.Queue()

    def read():
        for line in child.stdout:
            if line.startswith("GapTrail Studio "):
                output.put(line.strip())

    threading.Thread(target=read, daemon=True).start()
    try:
        line = output.get(timeout=20)
        address = re.fullmatch(
            r"GapTrail Studio "
            + re.escape(info.version)
            + r" http://127\.0\.0\.1:(\d+)/",
            line,
        )
        ensure(address, "startup")
        port = int(address[1])
        with build_opener(ProxyHandler({}), NoRedirect()).open(
            f"http://127.0.0.1:{port}/", timeout=8
        ) as response:
            page = response.read(60000).decode()
        ensure(
            f'name="studio-version" content="{info.version}"' in page
            and child.poll() is None,
            "startup",
        )
        return child, port
    except Exception:
        stop_child(child)
        raise


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *_args):
        return None


def stop_child(child):
    if child and child.poll() is None:
        child.terminate()
        try:
            child.wait(timeout=6)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait(timeout=6)


@contextmanager
def workspace(folder):
    """Prevent two packaged writers from diverging during a snapshot. OS releases on exit."""
    folder.mkdir(exist_ok=True, parents=True)
    with (folder / "studio.lock").open("a+b") as lease:
        try:
            if os.name == "nt":
                import msvcrt

                lease.seek(0)
                msvcrt.locking(lease.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise UpdateError("in_use") from exc
        yield


class Updater:
    def __init__(self, server, root=ROOT, current=VERSION):
        self.server = server
        self.root = root.resolve()
        self.current = current
        self.lock = threading.Lock()
        self.writers = 0
        self.offer = None
        self.expiry = 0
        self.child = None
        self.platform = "windows-x64" if os.name == "nt" else "standard"
        self.reason = "source"
        try:
            installed, platform = metadata(self.root)
            if installed == current and not (self.root / ".git").exists():
                self.platform = platform
                folder = self.root / ".gaptrail"
                self.reason = (
                    ""
                    if (folder == server.store.path.parent and not folder.is_symlink())
                    else "custom_data"
                )
                if (self.root / MARKER).exists():
                    self.reason = "previous"
                if os.getenv("GAPTRAIL_HOME"):
                    self.reason = "custom_data"
        except UpdateError:
            pass
        self.state = {
            "phase": "idle",
            "current": current,
            "manual": self.reason,
            "platform": self.platform,
        }

    def status(self):
        with self.lock:
            return self.state.copy()

    @contextmanager
    def writing(self):
        with self.lock:
            e.require(self.state["phase"] not in ACTIVE, "upgrading")
            self.writers += 1
        try:
            yield
        finally:
            with self.lock:
                self.writers -= 1

    def progress(self, phase, received=None):
        with self.lock:
            self.state["phase"] = phase
            if received is not None:
                self.state["received"] = received

    def fail(self, why):
        with self.lock:
            if self.child is not None:
                return
            self.offer = None
            self.state.update(phase="error", error=why)

    def check(self):
        with self.lock:
            if self.state["phase"] in ACTIVE | {"checking"}:
                return self.state.copy()
            self.state = {
                "phase": "checking",
                "current": self.current,
                "manual": self.reason,
                "platform": self.platform,
            }
            self.offer = None
        try:
            info = latest(self.platform)
            newer = numbers(info.version) > numbers(self.current)
            with self.lock:
                self.state.update(
                    phase="available" if newer else "current",
                    latest=info.version,
                    title=info.title,
                    size=info.size,
                )
                if newer and not self.reason:
                    self.offer = info
                    self.expiry = time.monotonic() + 900
                    self.state["ticket"] = secrets.token_hex(16)
        except UpdateError as exc:
            self.fail(str(exc))
        except (OSError, HTTPException):
            self.fail("network")
        except (TypeError, ValueError, KeyError):
            self.fail("invalid_release")
        except Exception:  # noqa: BLE001 - keep diagnostics out of the public status
            self.fail("failed")
        return self.status()

    def start(self, data):
        with self.lock:
            e.require(
                self.state["phase"] == "available"
                and not self.reason
                and self.offer
                and self.expiry > time.monotonic()
                and data.get("ticket") == self.state["ticket"]
                and data.get("version") == self.offer.version,
                "update_expired",
            )
            with self.server.jobs.lock:
                e.require(
                    not self.writers and not self.server.jobs.active, "update_busy"
                )
            info = self.offer
            self.offer = None
            self.state.pop("ticket")
            self.state.update(phase="downloading", received=0)
            threading.Thread(target=self.install, args=(info,), daemon=True).start()
            return self.state.copy()

    def install(self, info):
        try:
            ensure(
                not self.reason
                and numbers(info.version) > numbers(self.current)
                and info.platform == self.platform
            )
            target = destination(self.root, self.platform, info.version)
            ensure(not target.exists() and not target.is_symlink(), "exists")
            ensure(not (self.root / MARKER).exists(), "exists")
            archive = fetch(info, download_folder(self.root), self.progress)
            with tempfile.TemporaryDirectory(
                dir=self.root.parent, prefix=".gaptrail-stage-"
            ) as name:
                temp = Path(name)
                stage = temp / "app"
                stage.mkdir(mode=0o700)
                self.progress("extracting")
                unpack(archive, stage, info)
                self.progress("copying")
                snapshot(self.server.store.path, stage / ".gaptrail")
                marker = temp / "next.json"
                marker.write_text(
                    json.dumps({"version": info.version}), encoding="utf8"
                )
                ensure(not target.exists() and not target.is_symlink(), "exists")
                self.progress("starting")
                self.server.jobs.providers.close()
                stage.rename(target)
                child = None
                try:
                    child, port = start_updated(target, info)
                    ensure(child.poll() is None, "startup")
                    marker.replace(self.root / MARKER)
                except Exception as exc:
                    stop_child(child)
                    # Only move back the directory just created under this staging root.
                    if (
                        target.parent == self.root.parent
                        and not target.is_symlink()
                        and target.resolve() == target
                    ):
                        target.rename(stage)
                    raise UpdateError("startup") from exc
                self.child = child
                with self.lock:
                    self.state.update(phase="ready", port=port)
            print(
                f"GapTrail Studio {info.version} http://127.0.0.1:{port}/", flush=True
            )
            # Allow status polling and the browser redirect to finish before retiring.
            timer = threading.Timer(18, self.server.shutdown)
            timer.daemon = True
            timer.start()
        except UpdateError as exc:
            self.fail(str(exc))
        except sqlite3.Error:
            self.fail("backup")
        except (zipfile.BadZipFile, RuntimeError, EOFError):
            self.fail("package")
        except OSError:
            self.fail("storage")
        except Exception:  # noqa: BLE001 - release the write guard on worker failure
            self.fail("failed")
