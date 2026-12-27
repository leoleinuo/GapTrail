"""Replay local checks in a trusted Studio delivery ZIP without its database or a model."""

import argparse
import json
import sys
from zipfile import BadZipFile, ZipFile

from studio import engine as e
from studio import workflow as auto
from studio.store import run_browser


def read_release(path):
    """Check internal consistency before running code. This does not authenticate the author."""
    with ZipFile(path) as z:
        files = z.namelist()
        e.require("TASK.md" not in files, "draft workspace")
        for name, limit in (
            ("index.html", 1_500_000),
            ("checks.json", 8_000_000),
            ("trace.json", 60_000_000),
        ):
            e.require(
                files.count(name) == 1 and z.getinfo(name).file_size <= limit,
                "invalid archive",
            )
        source = z.read("index.html").decode("utf-8")
        p = json.loads(z.read("trace.json"))
        suite = json.loads(z.read("checks.json"))
    e.require(p["stage"] == 7 and not e.pending(p), "unapproved release")
    p["fields"]["build"]["source"] = source
    e.validated(p)
    run = p["runs"][-1]
    rel = p["releases"][-1]
    e.require(
        rel["hash"] == p["review"]["hash"] == p["candidate"]
        and rel["version"] == p["active"]
        and rel["build"] == run["build"],
        "approval mismatch",
    )
    policy = p["policy"]
    e.validate_policy(policy)
    e.require(
        run["rules"] == policy and run["policy"] == policy["version"], "policy mismatch"
    )
    e.require(
        suite == run["suite"] == e.checks(p) and 1 <= len(suite) <= 256,
        "suite mismatch",
    )
    for case in suite:
        e.validate_steps(case["steps"])
    e.require(e.complete_results(suite, policy, run["results"]), "incomplete evidence")
    return source, suite, policy


def read_delivery(path):
    """Read a bounded automated delivery. No extraction and no model calls."""
    with ZipFile(path) as z:
        files = z.namelist()
        if "delivery.json" not in files:
            return None
        e.require(
            files.count("delivery.json") == 1
            and z.getinfo("delivery.json").file_size <= 8_000_000,
            "invalid archive",
        )
        j = json.loads(z.read("delivery.json"))
        name = auto.EXT[j["product"]["kind"]]
        e.require(
            sorted(files) == sorted([name, "START.md", "delivery.json"])
            and z.getinfo(name).file_size <= 1_500_000,
            "invalid archive",
        )
        raw = z.read(name)
        j["content"] = raw.decode("utf-8-sig" if name == "data.csv" else "utf-8")
        j["status"] = "ready"
    e.require(raw == auto.file_bytes(j), "encoding mismatch")
    auto.valid_release(j)
    return j


def replay(path):
    j = read_delivery(path)
    if j is not None:
        expected = auto.digest(j)
        passed, results = auto.verify(j)
        e.require(auto.digest(j) == expected, "source mismatch")
        return passed, results, expected
    source, suite, policy = read_release(path)
    results = run_browser(source, suite, policy)
    return e.complete_results(suite, policy, results), results, e.digest(source)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", help="Release ZIP. Only replay code you trust.")
    args = parser.parse_args()
    try:
        passed, results, checksum = replay(args.release)
    except (
        KeyError,
        IndexError,
        TypeError,
        ValueError,
        AttributeError,
        RuntimeError,
        OSError,
        BadZipFile,
    ) as exc:
        print("Cannot verify release.", str(exc), file=sys.stderr)
        return 2
    for r in results:
        print(
            "PASS" if r["ok"] else "FAIL",
            r["id"],
            str(r["width"]) + "px" if "width" in r else r.get("label", ""),
            r.get("passNo", ""),
            r["error"],
        )
    print(
        f"{sum(r['ok'] for r in results)}/{len(results)} checks passed. SHA-256 {checksum}"
    )
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
