"""Exercise a locally built distribution outside the checkout and replay a product ZIP."""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.request import ProxyHandler, Request, build_opener
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def smoke(folder):
    with ZipFile(ROOT / "dist/GapTrail-Studio.zip") as package:
        assert not any(
            part in name.split("/")
            for part in (".local", ".gaptrail", "__pycache__", ".git")
            for name in package.namelist()
        )
        package.extractall(folder)
    basedir = folder / "GapTrail-Studio"
    assert (basedir / "docs/index.html").read_bytes() == (
        ROOT / "dist/GapTrail.html"
    ).read_bytes()
    subprocess.run(["node", "studio/runner.cjs", "--check"], cwd=basedir, check=True)
    args = [sys.executable, "-u", "studio.py", "--no-open"]
    with subprocess.Popen(
        args, cwd=basedir, stdout=subprocess.PIPE, text=True
    ) as server:
        try:
            url = server.stdout.readline().strip().split()[-1].rstrip("/")
            local = build_opener(ProxyHandler({}))
            with local.open(url, timeout=8) as page:
                key = re.search(
                    r'name="studio-key" content="([^"]+)"', page.read().decode()
                )[1]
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
        [sys.executable, "verify.py", str(file)], cwd=basedir, check=True, timeout=150
    )
    print("Portable distribution and independent replay passed.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="gaptrail-portable-") as work:
        smoke(Path(work))
