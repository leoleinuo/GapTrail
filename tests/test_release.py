"""Offline consistency checks for Studio releases and runtime pinning."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from studio import VERSION
from tools import package_studio as pkg


class ReleaseTests(unittest.TestCase):
    def test_consistent_version(self):
        version, driver = pkg.release_version("v" + VERSION)
        self.assertEqual(version, VERSION)
        self.assertRegex(driver, r"^\d+\.\d+\.\d+$")
        output = subprocess.check_output(
            [sys.executable, "studio.py", "--version"], cwd=pkg.ROOT, text=True
        )
        self.assertEqual(output.strip(), "GapTrail Studio " + version)

    def test_wrong_release_tag_is_rejected(self):
        with self.assertRaisesRegex(SystemExit, "Expected tag"):
            pkg.release_version("v0.0.0-invalid")

    def test_inconsistent_lock_or_changelog_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            for file in ("package.json", "package-lock.json", "CHANGELOG.md"):
                (work / file).write_bytes((pkg.ROOT / file).read_bytes())
            with patch.object(pkg, "ROOT", work):
                (work / "CHANGELOG.md").write_text("## wrong version", encoding="utf-8")
                with self.assertRaisesRegex(SystemExit, "changelog"):
                    pkg.release_version()
                lock = work / "package-lock.json"
                data = json.loads(lock.read_text(encoding="utf-8"))
                data["packages"][""]["version"] = "invalid"
                lock.write_text(json.dumps(data), encoding="utf-8")
                with self.assertRaisesRegex(SystemExit, "lockfile"):
                    pkg.release_version()

    def test_bad_cached_runtime_is_never_bundled(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(pkg, "CACHE", Path(tmp)),
        ):
            meta = json.loads(
                (pkg.ROOT / "tools/windows-runtimes.json").read_text(encoding="utf-8")
            )
            for item in meta.values():
                (pkg.CACHE / item["url"].split("/")[-1]).write_bytes(b"corrupt fixture")
                with self.assertRaisesRegex(SystemExit, "SHA-256 mismatch"):
                    pkg.artifact(item)
