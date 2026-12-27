"""Exercise a locally built distribution outside the checkout and replay a product ZIP."""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.request import ProxyHandler, Request, build_opener
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def smoke(folder, windows=False):
    version = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"]
    stem = "GapTrail-Studio-Windows-x64" if windows else "GapTrail-Studio"
    archive = ROOT / "dist" / (stem + ".zip")
    checksums = (ROOT / "dist/SHA256SUMS.txt").read_text(encoding="ascii")
    assert (
        f"{hashlib.sha256(archive.read_bytes()).hexdigest()}  {archive.name}"
        in checksums.splitlines()
    )
    with ZipFile(archive) as package:
        assert not any(
            part in name.split("/")
            for part in (".local", ".gaptrail", "__pycache__", ".git")
            for name in package.namelist()
        )
        package.extractall(folder)
    basedir = folder / (stem + "-v" + version)
    manifest = json.loads((basedir / "release.json").read_text(encoding="utf-8"))
    assert manifest["version"] == version and manifest["tag"] == "v" + version
    env = os.environ.copy()
    python = sys.executable
    if windows:
        assert os.name == "nt", "Windows smoke test requires a Windows x64 host."
        env["PATH"] = str(Path(os.environ["SystemRoot"]) / "System32")
        for key in ("NODE_PATH", "NODE_OPTIONS", "PYTHONPATH", "PYTHONHOME"):
            env.pop(key, None)
        assert not any(
            shutil.which(n, path=env["PATH"]) for n in ["python", "node", "npm"]
        )
        python = str(basedir / "runtime/python/python.exe")
        for n in [
            "runtime/node/LICENSE",
            "runtime/python/LICENSE.txt",
            "runtime/sources.json",
        ]:
            assert (basedir / n).is_file()
        got = subprocess.check_output(
            [env["COMSPEC"], "/d", "/c", "start-studio.cmd", "--version"],
            cwd=basedir,
            env=env,
            stdin=subprocess.DEVNULL,
            timeout=25,
            text=True,
        )
        assert "GapTrail Studio " + version in got, got
        print(
            "Windows launcher passed without system Python, Node.js or npm", flush=True
        )
    else:
        assert not (basedir / "runtime").exists()
        subprocess.run(
            ["node", "studio/runner.cjs", "--check"], cwd=basedir, check=True
        )
    env["GAPTRAIL_HOME"] = str(folder / "test-data")
    assert (basedir / "docs/index.html").read_bytes() == (
        ROOT / "dist/GapTrail.html"
    ).read_bytes()
    args = [python, "-X", "utf8", "-u", "studio.py", "--no-open"]
    with subprocess.Popen(
        args, cwd=basedir, env=env, stdout=subprocess.PIPE, encoding="utf8"
    ) as server:
        try:
            url = server.stdout.readline().strip().split()[-1].rstrip("/")
            local = build_opener(ProxyHandler({}))
            with local.open(url, timeout=8) as page:
                html = page.read().decode()
                assert f'name="studio-version" content="{version}"' in html
                assert page.headers["Server"].startswith("GapTrailStudio/" + version)
                key = re.search(r'name="studio-key" content="([^"]+)"', html)[1]
            with local.open(url + "/research", timeout=8) as page:
                assert b"gaptrail-research" in page.read()

            def api(path, data=None):
                request = Request(
                    url + "/api/" + path,
                    headers={
                        "X-Studio-Key": key,
                        "Origin": url,
                        "Content-Type": "application/json",
                    },
                    data=json.dumps(data).encode() if data else None,
                )
                with local.open(request, timeout=150) as response:
                    raw = response.read()
                    return (
                        raw
                        if response.headers.get_content_type() == "application/zip"
                        else json.loads(raw)
                    )

            p = api(
                "projects",
                {"name": "Feedback", "kind": "inbox", "idea": "Collect feedback"},
            )
            path = "p/" + p["id"]

            def action(name, **data):
                nonlocal p
                p = api(path, {"action": name, "revision": p["revision"], "data": data})

            action("advance")
            action("advance", owner="Test")
            action("advance")
            action("advance", notes="Exercise feedback", completed=[0, 1, 2])
            action("test")
            assert p["stage"] == 5 and len(p["runs"][-1]["results"]) == 6, p["stage"]
            assert p["runs"][-1]["studioVersion"] == version
            action("accept", reviewer="Release test", detail="Simulated acceptance")
            action(
                "release",
                version="1.0.0",
                notes="Smoke test",
                rollback="Revert",
                monitor="Check feedback",
            )
            file = folder / "product.zip"
            file.write_bytes(api(path + "/release/1.0.0"))
        finally:
            server.terminate()
            server.wait(timeout=10)
    subprocess.run(
        [python, "-X", "utf8", "verify.py", str(file)],
        cwd=basedir,
        env=env,
        check=True,
        timeout=150,
    )
    print("Portable distribution and independent replay passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--windows", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="GapTrail 安装测试 ") as work:
        smoke(Path(work), args.windows)
