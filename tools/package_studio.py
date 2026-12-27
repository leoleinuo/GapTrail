"""Build portable release assets from a clean npm ci installation."""

import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
DRIVER = Path("node_modules/playwright-core")
RUNTIME = (
    "LICENSE",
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
    "studio/templates/page.html",
    "studio/static/index.html",
    "studio/static/style.css",
    "studio/static/app.js",
    "docs/index.html",
)


def build():
    locked = json.loads((ROOT / "package-lock.json").read_text(encoding="utf-8"))
    expected = locked["packages"][DRIVER.as_posix()]["version"]
    driver = ROOT / DRIVER
    if not all(
        (driver / file).is_file()
        for file in ("package.json", "LICENSE", "NOTICE", "ThirdPartyNotices.txt")
    ):
        raise SystemExit("Run npm ci --ignore-scripts before packaging.")
    if (
        json.loads((driver / "package.json").read_text(encoding="utf-8"))["version"]
        != expected
    ):
        raise SystemExit(
            "Playwright version mismatch. Reinstall from package-lock.json."
        )
    DIST.mkdir(exist_ok=True)
    archive = DIST / "GapTrail-Studio.zip"
    files = {name: ROOT / name for name in RUNTIME}
    files["START-HERE.md"] = ROOT / "docs/start.md"
    for path in driver.rglob("*"):
        if path.is_symlink():
            raise SystemExit(f"Unexpected symbolic link in driver installation: {path}")
        if path.is_file():
            files[path.relative_to(ROOT).as_posix()] = path
    with ZipFile(archive, "w") as z:
        for name, src in sorted(files.items()):
            info = ZipInfo("GapTrail-Studio/" + name, (2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            raw = src.read_bytes()
            if name.endswith(".cmd"):
                raw = raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            z.writestr(info, raw, compress_type=ZIP_DEFLATED, compresslevel=9)
    research = DIST / "GapTrail.html"
    research.write_bytes((ROOT / "docs/index.html").read_bytes())
    checksums = "".join(
        f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}\n"
        for f in (archive, research)
    )
    (DIST / "SHA256SUMS.txt").write_text(checksums, encoding="ascii", newline="\n")
    print(checksums, end="")


if __name__ == "__main__":
    build()
