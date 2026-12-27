"""Offline updater contracts. Package handoff is exercised in update_smoke.py."""

import hashlib
import io
import json
import os
import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch
from zipfile import ZipFile, ZipInfo

from studio import engine
from studio import upgrade as u
from studio.store import Store


def fixture(version="0.10.0", platform="standard", payload=b"test"):
    filename = u.PACKAGES[platform] + ".zip"
    tag = "v" + version
    asset = {
        "name": filename,
        "size": len(payload),
        "state": "uploaded",
        "digest": "sha256:" + hashlib.sha256(payload).hexdigest(),
        "browser_download_url": f"{u.RELEASES}/download/{tag}/{filename}",
    }
    return {
        "tag_name": tag,
        "name": "Fixture",
        "draft": False,
        "prerelease": False,
        "assets": [asset],
    }


def files(version):
    return {
        "release.json": json.dumps(
            {"version": version, "tag": "v" + version, "platform": "standard"}
        ),
        "package.json": json.dumps({"version": version}),
        "studio.py": "# example",
        "studio/upgrade.py": "",
        "start-studio.cmd": "",
        "studio/runner.cjs": "",
        "studio/static/index.html": "<html></html>",
        "node_modules/playwright-core/package.json": "{}",
    }


class UpgradeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("GAPTRAIL_HOME", None)
        self.folder = Path(tmp.name).resolve()
        self.root = self.folder / "v0.9.0"
        self.root.mkdir()
        for f, value in files("0.9.0").items():
            path = self.root / f
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text(value, encoding="utf8")
        self.store = Store(self.root / ".gaptrail")
        self.data = self.store.path.parent
        (self.data / "update-settings.json").write_text(
            json.dumps({"downloads": str(self.folder)}), encoding="utf8"
        )
        self.srv = SimpleNamespace(
            store=self.store,
            jobs=SimpleNamespace(active={}, lock=threading.Lock(), providers=Mock()),
            shutdown=Mock(),
        )
        self.manager = u.Updater(self.srv, self.root, "0.9.0")
        self.info = u.parse_release(fixture(), "standard")

    def archive(self, extra=None, version="0.10.0"):
        path = self.folder / "example.zip"
        prefix = "GapTrail-Studio-v0.10.0/"
        with ZipFile(path, "w") as z:
            for file, body in files(version).items():
                z.writestr(prefix + file, body)
            if extra:
                if extra == "sym":
                    item = ZipInfo(prefix + "link")
                    item.external_attr = 0o120777 << 16
                    z.writestr(item, "studio.py")
                else:
                    z.writestr(prefix + extra, "ignored")
        return path, u.parse_release(fixture(payload=path.read_bytes()), "standard")

    def test_semantic_versions_and_stable_releases_only(self):
        self.assertGreater(u.numbers("0.10.0"), u.numbers("0.9.99"))
        for version in (
            "0.1",
            "1.01.0",
            "1.0.0-beta",
            "v1.0.0",
            "1.0.0/../x",
            "1.0.0\n",
        ):
            with self.assertRaises(u.UpdateError):
                u.numbers(version)
        for prop in ("draft", "prerelease"):
            with self.assertRaises(u.UpdateError):
                u.parse_release(fixture() | {prop: True}, "standard")
        for field, value in (
            ("digest", None),
            ("browser_download_url", "https://example.org/other.zip"),
            ("size", u.MAX_ZIP + 1),
            ("state", "new"),
        ):
            doc = fixture()
            doc["assets"][0][field] = value
            with self.assertRaises(u.UpdateError):
                u.parse_release(doc, "standard")
        with self.assertRaises(u.UpdateError):
            u.parse_release(fixture(), "windows-x64")

    def test_untrusted_redirect_is_rejected(self):
        for dest in (
            "https://example.org/file",
            "http://github.com/" + u.REPO + "/releases/latest",
            "https://github.com/other/repo/releases/file",
            "https://github.com@example.org/file",
        ):
            with self.assertRaises(u.UpdateError):
                u.GitHubRedirects().redirect_request(None, None, 302, "", {}, dest)

    def test_check_has_no_remote_user_data_and_never_downgrades(self):
        with patch.object(
            u, "request", return_value=io.BytesIO(json.dumps(fixture("0.8.0")).encode())
        ) as request:
            result = self.manager.check()
            request.assert_called_once_with(u.API, 12)
        self.assertEqual(result["phase"], "current")
        self.assertNotIn("ticket", result)
        self.assertNotIn(str(self.folder), json.dumps(result))
        with self.assertRaises(engine.Invalid):
            self.manager.start(result)

    def test_concurrent_check_uses_one_request_and_one_offer(self):
        active = threading.Event()
        resume = threading.Event()

        def wait_for_reply(_platform):
            active.set()
            if not resume.wait(timeout=5):
                raise TimeoutError
            return self.info

        with patch.object(u, "latest", side_effect=wait_for_reply) as query:
            worker = threading.Thread(target=self.manager.check)
            worker.start()
            try:
                self.assertTrue(active.wait(timeout=3))
                self.assertEqual(self.manager.check()["phase"], "checking")
                self.assertNotIn("ticket", self.manager.status())
            finally:
                resume.set()
                worker.join(timeout=5)
            query.assert_called_once_with("standard")
        self.assertEqual(self.manager.status()["phase"], "available")
        self.assertIn("ticket", self.manager.status())

    def test_manual_or_custom_installation_cannot_self_update(self):
        with patch.object(u, "latest", return_value=self.info):
            for folder in (self.folder, self.root):
                self.srv.store = Store(self.folder / "external")
                updater = u.Updater(self.srv, folder, "0.9.0")
                state = updater.check()
                self.assertEqual(state["phase"], "available")
                self.assertTrue(state["manual"])
                self.assertNotIn("ticket", state)
                with self.assertRaises(engine.Invalid):
                    updater.start(state)

    def test_active_job_write_and_stale_ticket_block_install(self):
        with patch.object(u, "latest", return_value=self.info):
            state = self.manager.check()
        request = {"version": self.info.version, "ticket": state["ticket"]}
        with self.assertRaisesRegex(engine.Invalid, "expired"):
            self.manager.start(request | {"ticket": "old"})
        with self.assertRaisesRegex(engine.Invalid, "expired"):
            self.manager.start(request | {"version": "99.9.9"})
        with self.manager.writing(), self.assertRaisesRegex(engine.Invalid, "busy"):
            self.manager.start(request)
        self.srv.jobs.active["job"] = True
        with self.assertRaisesRegex(engine.Invalid, "busy"):
            self.manager.start(request)
        self.manager.progress("copying")
        with (
            self.assertRaisesRegex(engine.Invalid, "upgrading"),
            self.manager.writing(),
        ):
            pass

    def test_incorrect_bytes_and_cache_never_install(self):
        with (
            patch.object(u, "request", return_value=io.BytesIO(b"nope")),
            self.assertRaisesRegex(u.UpdateError, "integrity"),
        ):
            u.fetch(self.info, self.folder, Mock())
        target = self.folder / "GapTrail-Studio-v0.10.0.zip"
        self.assertFalse(target.exists())
        target.write_bytes(b"mine")
        with self.assertRaisesRegex(u.UpdateError, "cache"):
            u.fetch(self.info, self.folder, Mock())
        self.assertEqual(target.read_bytes(), b"mine")

    def test_zip_paths_links_and_inconsistent_metadata(self):
        for index, extra in enumerate(
            (
                "../escape",
                "/absolute",
                "..\\escape",
                "C:/file",
                "a:stream",
                "sym",
                ".gaptrail/studio.sqlite3",
                "local-runtime.json",
                "gaptrail-next.json",
                "STUDIO.PY",
                "con.txt",
                None,
            )
        ):
            stage = self.folder / f"stage{index}"
            stage.mkdir()
            path, info = self.archive(extra, version="0.10.0" if extra else "0.8.1")
            with (
                self.subTest(index=index, extra=extra),
                self.assertRaises(u.UpdateError),
            ):
                u.unpack(path, stage, info)
        self.assertFalse((self.folder / "escape").exists())

    def test_backup_retains_wal_and_local_preferences(self):
        pref = self.data / "local-runtime.json"
        pref.write_bytes(b'{"example":true}')
        to = self.folder / "copy"
        with self.store.connect() as connection:
            connection.execute("INSERT INTO upstream VALUES(1,'day','{}')")
            connection.commit()
            u.snapshot(self.store.path, to)
        self.assertEqual((to / pref.name).read_bytes(), pref.read_bytes())
        with sqlite3.connect(to / "studio.sqlite3") as check:
            self.assertEqual(
                check.execute("SELECT day FROM upstream").fetchone()[0], "day"
            )
        check.close()
        self.assertFalse((to / "studio.lock").exists())

    def test_start_failure_preserves_old_launcher_and_does_not_overwrite(self):
        path, info = self.archive()
        with (
            patch.object(u, "request", return_value=io.BytesIO(path.read_bytes())),
            patch.object(
                u, "start_updated", side_effect=OSError("personal diagnostic")
            ),
        ):
            self.manager.install(info)
        self.assertEqual(self.manager.status()["error"], "startup")
        self.assertNotIn("personal", str(self.manager.status()))
        self.assertFalse((self.root / u.MARKER).exists())
        target = u.destination(self.root, "standard", info.version)
        self.assertFalse(target.exists())
        target.mkdir()
        (target / "user-file").write_text("keep")
        self.manager.install(info)
        self.assertEqual(self.manager.status()["error"], "exists")
        self.assertEqual((target / "user-file").read_text(), "keep")

    def test_workspace_lock_and_broken_forwarding_marker(self):
        with (
            u.workspace(self.data),
            self.assertRaises(u.UpdateError),
            u.workspace(self.data),
        ):
            pass
        with u.workspace(self.data):
            pass
        for val in ("../x", "0.1.0", "1.0.0"):
            (self.root / u.MARKER).write_text(json.dumps({"version": val}))
            self.assertEqual(u.next_install(self.root), self.root)
