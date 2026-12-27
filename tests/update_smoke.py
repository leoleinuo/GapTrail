"""Upgrade a disposable package, check migration and exercise both launch paths offline."""

import argparse
import json
import os
import runpy
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from studio import VERSION, upgrade


def smoke(work, windows):
    platform = "windows-x64" if windows else "standard"
    stem = upgrade.PACKAGES[platform]
    archive = ROOT / "dist" / (stem + ".zip")
    old = "0.0.1"
    with ZipFile(archive) as z:
        z.extractall(work)
    before = work / ("v" + old)
    (work / (stem + "-v" + VERSION)).rename(before)
    for name in ("release.json", "package.json"):
        path = before / name
        doc = json.loads(path.read_text(encoding="utf8"))
        doc["version"] = old
        if name == "release.json":
            doc["tag"] = "v" + old
        path.write_text(json.dumps(doc), encoding="utf8")
    data = before / ".gaptrail"
    data.mkdir()
    download = work / "downloads"
    download.mkdir()
    (data / "update-settings.json").write_text(
        json.dumps({"downloads": str(download)}), encoding="utf8"
    )
    (data / "local-runtime.json").write_text('{"example":true}', encoding="utf8")
    service = runpy.run_path(str(ROOT / "studio.py"))
    service["Handler"].log_message = lambda *_: None
    srv = service["serve"](data)
    srv.store.new({"name": "Example", "idea": "Example workspace", "kind": "inbox"})
    srv.updater = upgrade.Updater(srv, before, old)
    info = upgrade.Release(
        VERSION,
        platform,
        archive.stat().st_size,
        upgrade.digest_file(archive),
        "GapTrail Studio v" + VERSION,
    )

    def fixture(url, *_):
        if url != info.url:
            raise AssertionError("Unexpected origin")
        return archive.open("rb")

    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        with (
            patch.object(upgrade, "latest", return_value=info),
            patch.object(upgrade, "request", side_effect=fixture),
        ):
            node = str(before / "runtime/node/node.exe") if windows else "node"
            subprocess.run(
                [
                    node,
                    str(ROOT / "tests/update.e2e.cjs"),
                    f"http://127.0.0.1:{srv.server_port}/",
                    VERSION,
                ],
                check=True,
                timeout=120,
                cwd=ROOT,
            )
        assert srv.updater.status()["phase"] == "ready"
        after = work / ("v" + VERSION)
        assert upgrade.next_install(before) == after
        for name in ("local-runtime.json", "update-settings.json"):
            assert (after / ".gaptrail" / name).read_bytes() == (
                data / name
            ).read_bytes()
        assert (
            upgrade.digest_file(download / (stem + "-v" + VERSION + ".zip")) == info.sha
        )
        assert (data / "studio.sqlite3").is_file()
        for extra, expected in (([], VERSION), (["--this-version"], old)):
            raw = subprocess.check_output(
                [*upgrade.command(before), *extra, "--version"], cwd=before, timeout=15
            )
            assert raw.decode().strip() == "GapTrail Studio " + expected
        print(
            "Verified migration, archived version, automatic relaunch and rollback",
            platform,
        )
    finally:
        srv.shutdown()
        srv.jobs.close()
        srv.server_close()
        upgrade.stop_child(srv.updater.child)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--windows", action="store_true")
    args = parser.parse_args()
    with (
        tempfile.TemporaryDirectory(prefix="GapTrail upgrade 测试 ") as folder,
        patch.dict(os.environ, {"GAPTRAIL_HOME": ""}),
    ):
        smoke(Path(folder).resolve(), args.windows)
