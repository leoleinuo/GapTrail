"""Lifecycle rules shared by the HTTP service and offline tests."""

import datetime as dt
import hashlib
import json
import re
import secrets

from . import VERSION
from .catalog import starter

STAGES = (
    "requirements",
    "plan",
    "design",
    "build",
    "test",
    "experience",
    "release",
    "live",
)
BASE = {
    "version": 1,
    "widths": [390, 1366],
    "repeat": 1,
    "note": "Baseline",
    "accessibility": False,
    "watch": False,
    "upstream": {"github/spec-kit": "v1.5.1", "microsoft/playwright": "v1.66.1"},
}
COMMANDS = {"click", "fill", "text", "equals", "count", "visible", "value", "press"}


class Invalid(ValueError):
    """An action did not satisfy its stage rules."""


def require(condition, why):
    if not condition:
        raise Invalid(why)


def text(value, key, length=4000):
    require(isinstance(value, str) and value.strip() and len(value) <= length, key)
    return value.strip()


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def digest(raw):
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def record(p, action, detail=""):
    p["updated"] = now()
    p["events"].append(
        {"time": p["updated"], "action": action, "cycle": p["cycle"], "detail": detail}
    )


def create(data, policy):
    kind = data.get("kind")
    require(kind in ("estimate", "inbox", "custom"), "kind")
    name = text(data.get("name"), "name", 90)
    lang = "zh" if data.get("lang") == "zh" else "en"
    idea = text(data.get("idea"), "idea")
    p = {
        "id": secrets.token_hex(8),
        "name": name,
        "kind": kind,
        "lang": lang,
        "revision": 1,
        "stage": 0,
        "cycle": 1,
        "policy": policy,
        "fields": starter(kind, name, idea, lang),
        "events": [],
        "runs": [],
        "issues": [],
        "releases": [],
        "active": "",
        "candidate": "",
        "review": None,
        "research": "",
        "feedback": [],
        "buildNo": 0,
    }
    if data.get("research"):
        p["research"] = text(data["research"], "research", 60000)
    record(p, "create", kind)
    return p


def validate_policy(data):
    widths = data.get("widths")
    require(
        isinstance(widths, list)
        and 2 <= len(widths) <= 4
        and all(type(w) is int and 320 <= w <= 1920 for w in widths)
        and min(widths) <= 430
        and max(widths) >= 1024
        and len(set(widths)) == len(widths),
        "widths",
    )
    repeat = data.get("repeat")
    require(type(repeat) is int and 1 <= repeat <= 3, "repeat")
    require(
        all(type(data.get(k, False)) is bool for k in ("accessibility", "watch")),
        "method",
    )
    return widths, repeat


def validate_steps(raw):
    source = text(raw, "steps", 3600)
    require(not re.search(r"[\v\f\x1c-\x1e\x85\u2028\u2029]", source), "steps")
    steps = source.splitlines()
    require(len(steps) <= 25, "steps")
    assertions = 0
    for line in steps:
        if not line.strip():
            continue
        parts = line.strip().split(maxsplit=2)
        require(
            len(parts) >= 2 and parts[0] in COMMANDS and len(parts[1]) <= 160, "steps"
        )
        op = parts[0]
        require(len(parts) == (2 if op in ("click", "visible") else 3), "steps")
        if op == "count":
            require(re.fullmatch(r"[0-9]{1,5}", parts[2]), "steps")
        if op == "press":
            require(
                parts[2] in ("Enter", "Escape", "Tab", "Space", "ArrowDown", "ArrowUp"),
                "steps",
            )
        if op in ("text", "equals", "count", "visible", "value"):
            assertions += 1
    require(assertions > 0, "assertions")


def editable(p, data, final):
    """Accept only the current stage's editable keys, never browser-supplied outcomes."""
    idx = p["stage"]
    require(idx <= 3 and isinstance(data, dict), "stage")
    key = STAGES[idx]
    dst = p["fields"][key]
    for k, value in data.items():
        require(k in dst, "field")
        if k == "cases":
            require(isinstance(value, list) and 1 <= len(value) <= 16, "cases")
            if idx == 0:
                require(len(value) >= p.get("builtCriteria", 0), "retained")
            if idx == 2:
                require(
                    len(value) == len(p["fields"]["requirements"]["cases"]), "cases"
                )
            items = []
            for i, row in enumerate(value):
                require(isinstance(row, dict), "cases")
                original = dst["cases"][i] if i < len(dst["cases"]) else {}
                new = {k: original.get(k, "") for k in ("title", "task", "steps")}
                for field in ("title",) if idx == 0 else ("task", "steps"):
                    field_value = row.get(field, "")
                    require(
                        isinstance(field_value, str) and len(field_value) <= 3600, field
                    )
                    new[field] = field_value
                if idx == 2:
                    new["title"] = p["fields"]["requirements"]["cases"][i]["title"]
                items.append(new)
            dst[k] = items
        elif k == "completed":
            require(
                isinstance(value, list) and all(type(n) is int for n in value),
                "completed",
            )
            dst[k] = sorted(set(value))
        elif k in ("rate", "capacity", "hours", "budget"):
            require(type(value) in (float, int) and 0 <= value <= 1e8, k)
            dst[k] = value
        else:
            require(
                isinstance(value, str)
                and len(value) <= (350000 if k == "source" else 4000),
                k,
            )
            dst[k] = value
    if not final:
        return
    for k, v in dst.items():
        if isinstance(v, str):
            text(v, k, 350000 if k == "source" else 4000)
    if idx == 0:
        for c in dst["cases"]:
            text(c["title"], "criteria", 320)
        require(
            len({c["title"].strip() for c in dst["cases"]}) == len(dst["cases"]),
            "duplicate",
        )
        p["fields"]["design"]["cases"] = [dict(c) for c in dst["cases"]]
    if idx == 1:
        require(
            dst["choice"] in ("A", "B") and dst["a"].strip() != dst["b"].strip(),
            "choice",
        )
        require(0.01 <= dst["capacity"] <= 24 and dst["hours"] >= 0.01, "capacity")
        require(round(dst["hours"] * dst["rate"], 2) <= dst["budget"], "budget")
    if idx == 2:
        for c in dst["cases"]:
            text(c["task"], "task", 500)
            validate_steps(c["steps"])
        p["fields"]["requirements"]["cases"] = [dict(c) for c in dst["cases"]]
    if idx == 3:
        require(
            dst["completed"] == list(range(len(p["fields"]["design"]["cases"]))),
            "completed",
        )
        require(
            re.search(
                r"<(?:html|body|main|section|div|form)\b", dst["source"], re.IGNORECASE
            ),
            "source",
        )
        for issue in pending(p):
            if issue["hash"] == digest(dst["source"]) and issue["kind"] == "ux":
                raise Invalid("unchanged")
            if (
                issue["hash"] == digest(dst["source"])
                and issue["kind"] == "test"
                and issue["testHash"] == digest(json.dumps(checks(p)))
            ):
                raise Invalid("unchanged")


def pending(p):
    return [issue for issue in p["issues"] if issue["state"] != "closed"]


def checks(p):
    cases = [
        {"id": f"R{n + 1}", "title": c["title"], "steps": c["steps"]}
        for n, c in enumerate(p["fields"]["design"]["cases"])
    ]
    for issue in p["issues"]:
        if issue.get("steps"):
            cases.append(
                {"id": issue["id"], "title": issue["detail"], "steps": issue["steps"]}
            )
    return cases


def complete_results(suite, policy, results):
    expected = {
        (c["id"], w, r + 1)
        for c in suite
        for w in policy["widths"]
        for r in range(policy["repeat"])
    }
    require(
        len(results) == len(expected)
        and {(r["id"], r["width"], r["passNo"]) for r in results} == expected
        and all(type(r["ok"]) is bool for r in results),
        "incomplete",
    )
    return all(r["ok"] for r in results)


def defect(p, kind, detail, ref, steps=""):
    item = {
        "id": "D" + str(len(p["issues"]) + 1),
        "kind": kind,
        "detail": detail,
        "ref": ref,
        "steps": steps,
        "state": "open",
        "hash": p["candidate"],
        "testHash": digest(json.dumps(checks(p))),
        "cycle": p["cycle"],
        "opened": now(),
    }
    p["issues"].append(item)
    record(p, "defect", item["id"] + " · " + ref)


def validated(p):
    require(
        p["runs"]
        and p["runs"][-1]["ok"]
        and p["runs"][-1]["hash"] == p["candidate"]
        and p["candidate"] == digest(p["fields"]["build"]["source"])
        and p["runs"][-1]["build"] == p["buildNo"],
        "unverified",
    )


def apply(p, action, data, runner=None, policy=None):
    """Mutate a working copy. The caller commits atomically on successful return only."""
    stage = p["stage"]
    fields = p["fields"]
    if action in ("save", "advance"):
        final = action == "advance"
        editable(p, data, final)
        if final:
            if stage == 3:
                p["builtCriteria"] = len(fields["design"]["cases"])
                p["buildNo"] += 1
                p["candidate"] = digest(fields["build"]["source"])
                for item in pending(p):
                    item.update(
                        state="retest",
                        fix=fields["build"]["notes"],
                        fixBuild=p["buildNo"],
                    )
            p["stage"] += 1
        record(p, action, STAGES[stage])
    elif action == "reopen":
        target = data.get("target")
        require(
            type(target) is int and 0 <= target < stage < 7 and target <= 3, "stage"
        )
        p.update(stage=target, candidate="", review=None)
        fields["build"].update(completed=[], notes="")
        record(p, action, STAGES[target])
    elif action == "test":
        require(
            stage == 4
            and runner is not None
            and digest(fields["build"]["source"]) == p["candidate"],
            "stage",
        )
        suite = checks(p)
        results = runner(fields["build"]["source"], suite, p["policy"])
        ok = complete_results(suite, p["policy"], results)
        p["runs"].append(
            {
                "time": now(),
                "id": len(p["runs"]) + 1,
                "studioVersion": VERSION,
                "build": p["buildNo"],
                "hash": p["candidate"],
                "results": results,
                "ok": ok,
                "cycle": p["cycle"],
                "policy": p["policy"]["version"],
                "suite": suite,
                "rules": p["policy"],
                "notes": fields["build"]["notes"],
                "tasks": [c["task"] for c in fields["design"]["cases"]],
            }
        )
        if not ok:
            failures = [r for r in results if not r["ok"]]
            for ref in sorted({r["id"] for r in failures}):
                sample = next(r for r in failures if r["id"] == ref)
                defect(
                    p,
                    "test",
                    str(sample["width"]) + "px · " + sample["error"][:500],
                    ref,
                )
            p["stage"] = 3
            fields["build"].update(completed=[], notes="")
        else:
            p["stage"] = 5
        record(p, "passed" if ok else "failed", str(len(results)))
    elif action in ("reject", "accept"):
        require(stage == 5, "stage")
        validated(p)
        detail = text(data.get("detail"), "detail")
        reviewer = text(data.get("reviewer"), "reviewer", 110)
        if action == "reject":
            steps = data.get("steps", "")
            if steps:
                validate_steps(steps)
            ref = data.get("ref")
            require(ref in [c["id"] for c in checks(p)], "ref")
            defect(p, "ux", detail, ref, steps)
            p["issues"][-1]["reporter"] = reviewer
            p["stage"] = 3
            fields["build"].update(completed=[], notes="")
        else:
            require(
                all(
                    i["state"] == "retest" and i["fixBuild"] == p["buildNo"]
                    for i in pending(p)
                ),
                "unverified",
            )
            for i in pending(p):
                i.update(state="closed", closed=now(), verifiedBy=reviewer)
            p["review"] = {
                "detail": detail,
                "reviewer": reviewer,
                "hash": p["candidate"],
                "time": now(),
            }
            p["stage"] = 6
        record(p, action, reviewer)
    elif action == "release":
        require(stage == 6, "stage")
        validated(p)
        require(
            not pending(p) and p["review"] and p["review"]["hash"] == p["candidate"],
            "unverified",
        )
        version = text(data.get("version"), "version", 32)
        require(
            re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", version)
            and version not in [r["version"] for r in p["releases"]],
            "version",
        )
        rel = {
            "version": version,
            "notes": text(data.get("notes"), "notes"),
            "rollback": text(data.get("rollback"), "rollback"),
            "monitor": text(data.get("monitor"), "monitor"),
            "cycle": p["cycle"],
            "time": now(),
            "hash": p["candidate"],
            "build": p["buildNo"],
        }
        p["releases"].append(rel)
        p.update(active=version, stage=7)
        record(p, action, version)
    elif action == "feedback":
        require(stage == 7, "stage")
        note = text(data.get("detail"), "detail")
        feedback = {
            "detail": note,
            "version": p["active"],
            "time": now(),
            "target": fields["requirements"]["metric"],
        }
        if data.get("outcome"):
            feedback["outcome"] = text(data["outcome"], "outcome")
        actual = data.get("actual")
        if actual is not None:
            require(type(actual) in (float, int) and 0 <= actual <= 1e8, "actual")
            plan = fields["plan"]
            feedback.update(
                actual=actual,
                planned=plan["hours"],
                cost=round(plan["rate"] * actual, 2),
                budget=plan["budget"],
            )
        p["feedback"].append(feedback)
        p.update(
            cycle=p["cycle"] + 1, stage=0, review=None, candidate="", policy=policy
        )
        fields["build"].update(completed=[], notes="")
        record(p, action, note)
    else:
        raise Invalid("action")
    p["revision"] += 1
    return p
