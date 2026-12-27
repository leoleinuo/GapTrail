"""Synthetic sessions for offline workflow tests and the browser journey."""

import io
import json
import os
import tempfile
import threading
import time
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from studio import engine as e
from studio import providers
from studio import workflow as w
from studio.jobs import Jobs
from studio.privacy import check_private, minimal_env
from studio.store import Conflict, Store
from verify import read_delivery, replay

HTML = """<!doctype html><html lang="en"><head><title>Counter</title></head>
<body><main><h1>Counter</h1><button id="inc">Add</button>
<output id="number">0</output></main>
<script>let i=0;document.querySelector('#inc').onclick=()=>{
document.querySelector('#number').textContent=String(++i);
}</script></body></html>"""


class Fixture:
    """No connections or model configuration. Responses are entirely scripted."""

    def __init__(self, kind="app", reject=False, broken=False):
        self.kind = kind
        self.reject = reject
        self.broken = broken
        self.calls = []
        self.ident = "private-model-identifier"

    def detect(self):
        return ["ollama"]

    def connect(self, provider):
        assert provider == "ollama"
        return self

    def close(self):
        pass

    def ask(self, system, payload, schema=None, limit=900):
        self.calls.append(deepcopy(payload))
        if schema is None:
            if self.kind == "report":
                return "# Release\n\n## Start\nCheck a backup.\n\n## Stop\nRestore if the check fails."
            return HTML.replace("++i", "i") if self.broken else HTML
        fields = schema["properties"]
        if "kind" in fields:
            return {
                "kind": self.kind,
                "title": "Counter",
                "user": "Operator",
                "outcome": "Count clicks",
                "criteria": ["Add once", "Add twice"],
                "limits": "One device",
            }
        if "options" in fields:
            return {
                "options": ["Inline", "External"],
                "decision": "Inline",
                "rationale": "Offline",
                "risk": "Refresh resets",
                "scope": "Single page",
            }
        if "contract" in fields:
            design = {
                "structure": "One column",
                "interaction": "Click",
                "contract": "Use #inc",
                "edge_cases": "Two clicks",
            }
            if self.kind == "app":
                design["elements"] = [
                    {"id": "inc", "role": "button", "label": "Add"},
                    {"id": "number", "role": "output", "label": "Count"},
                ]
            return design
        if "cases" in fields:
            return {
                "cases": [
                    {
                        "goal": f"Add {n}",
                        "actions": ["click #inc"] * n,
                        "check": f"equals #number {n}",
                    }
                    for n in (1, 2)
                ]
            }
        if "sections" in fields:
            return {
                "sections": [
                    {"heading": "Start", "objective": "Prepare a backup"},
                    {"heading": "Stop", "objective": "Restore after failure"},
                ]
            }
        if "bodies" in fields:
            return {"bodies": ["- Check a backup.", "- Restore if the check fails."]}
        if "required" in fields:
            return {"required": ["Start", "Stop"], "verify": "Check completeness"}
        if "headers" in fields:
            return {
                "headers": ["Start", "Stop"],
                "rows": [["=1+2", "-2"], [" +command", "@command"]],
            }
        if "edits" in fields:
            old = payload["previous"]
            if "String(i)" in old:
                return {"edits": [{"before": "String(i)", "after": "String(++i)"}]}
            return {
                "edits": [{"before": "</main>", "after": "<p>Click to add.</p></main>"}]
            }
        if "verdict" in fields:
            verdict = "repair" if self.reject else "pass"
            self.reject = False
            return {
                "verdict": verdict,
                "finding": "Check the button wording",
                "next_step": "Clarify",
            }
        if "instructions" in fields:
            return {
                "instructions": "Use the button",
                "limitations": "Local",
                "follow_up": "Check clarity",
            }
        raise AssertionError(fields)


def passing(source, suite, policy):
    assert policy["accessibility"] and policy["usability"]
    return [
        {
            "id": c["id"],
            "width": width,
            "passNo": k + 1,
            "error": "",
            "ok": True,
            "observation": "Counter",
        }
        for width in policy["widths"]
        for k in range(policy["repeat"])
        for c in suite
    ]


def failed(source, suite, policy):
    rows = passing(source, suite, policy)
    rows[0].update(ok=False, error="Wrong number", image="unshared")
    return rows


def new():
    return {
        "status": "running",
        "request": "Private original request",
        "version": "1.0.0",
        "language": "en",
        "policy": e.BASE | {"accessibility": True},
        "sessions": [],
        "runs": [],
        "repairs": [],
    }


class WorkflowTests(unittest.TestCase):
    def test_repair_then_retest_and_review_same_bytes(self):
        j = new()

        def check(src, suite, policy):
            return (failed if "String(i)" in src else passing)(src, suite, policy)

        model = Fixture(broken=True, reject=True)
        w.run(j, model, lambda: None, check)
        self.assertEqual([r["ok"] for r in j["runs"]], [False, True, True])
        self.assertEqual(len(j["repairs"]), 2)
        self.assertEqual(j["review_hash"], w.digest(j))
        self.assertEqual([s["role"] for s in j["sessions"]].count("review"), 2)
        self.assertNotIn("image", j["runs"][0]["results"][0])
        blob = w.bundle(j)
        with ZipFile(io.BytesIO(blob)) as z:
            self.assertEqual(
                sorted(z.namelist()), ["START.md", "delivery.json", "index.html"]
            )
            summary = z.read("delivery.json").decode()
            for value in (
                model.ident,
                j["request"],
                "unshared",
                "local-runtime.json",
                "baseline",
            ):
                self.assertNotIn(value, summary)
        self.assertEqual(read_delivery(io.BytesIO(blob))["content"], j["content"])

    def test_tampering_or_missing_results_blocks_download(self):
        j = new()
        w.run(j, Fixture(), lambda: None, passing)
        for change in (
            lambda v: v.update(content="different"),
            lambda v: v["qa"]["cases"][0].update(steps="visible h1"),
            lambda v: v["runs"][-1]["results"].pop(),
            lambda v: v["review"].update(verdict="repair"),
            lambda v: v["policy"].update(repeat=3),
        ):
            bad = deepcopy(j)
            change(bad)
            with self.assertRaises(e.Invalid):
                w.bundle(bad)
        with ZipFile(io.BytesIO(w.bundle(j))) as z:
            changed = io.BytesIO()
            with ZipFile(changed, "w") as out:
                for n in z.namelist():
                    out.writestr(n, HTML if n == "index.html" else z.read(n))
        with self.assertRaises(e.Invalid):
            read_delivery(changed)

    def test_never_pass_after_repair_limit_or_unsupported_scope(self):
        for model, err in (
            (Fixture(), "repair_limit"),
            (Fixture("unsupported"), "scope"),
        ):
            j = new()
            with self.assertRaisesRegex(e.Invalid, err):
                w.run(j, model, lambda: None, failed)
            self.assertEqual(len(j["repairs"]), 2 if err == "repair_limit" else 0)
            with self.assertRaises(e.Invalid):
                w.bundle(j)

    def test_document_and_spreadsheet_replay_offline(self):
        for kind in ("report", "table"):
            j = new()
            w.run(
                j,
                Fixture(kind),
                lambda: None,
                lambda *_: self.fail("Should not use a browser"),
            )
            self.assertTrue(replay(io.BytesIO(w.bundle(j)))[0])
            if kind == "table":
                self.assertTrue(w.file_bytes(j).startswith(b"\xef\xbb\xbf"))
                self.assertIn("'=1+2,-2", j["content"])
                self.assertIn("'@command", j["content"])
                j["content"] = "Start,Stop\n-data,x\n"
            else:
                j["content"] = "# Title\n## Start\nTODO\n## Stop\n"
            self.assertFalse(w.verify(j)[0])

    def test_document_rubric_is_not_literal_text(self):
        plan = {
            "sections": [
                {"heading": "开场：介绍目的", "objective": "说明流程"},
                {"heading": "试用", "objective": "提供任务"},
            ]
        }
        with patch("studio.workflow.task", return_value=plan):
            qa = w.document_plan(None, {})
        self.assertEqual(qa["required"], ["开场", "试用"])
        self.assertIn("介绍目的", qa["objectives"][0])
        j = new() | {
            "product": {"kind": "report"},
            "qa": qa,
            "content": "# 访谈\n## 开场\n- 说明今天要解决什么\n- 讲解安排\n## 试用\n- 输入工时并报价",
        }
        self.assertTrue(w.verify(j)[0])
        for body in (
            "## 试用\n- 内容\n## 开场\n- 内容",
            "## 开场\n## 试用\n- 内容",
            "## 开场\n~~~\n## 试用\n~~~\n- 内容",
        ):
            j["content"] = "# 访谈\n" + body
            self.assertFalse(w.verify(j)[0])

    def test_legacy_document_evidence_still_replays(self):
        j = new() | {
            "product": {"kind": "report", "title": "Release"},
            "qa": {"required": ["Start", "Stop"], "verify": "Check"},
        }
        w.run(j, Fixture("report"), lambda: None, passing)
        self.assertTrue(replay(io.BytesIO(w.bundle(j)))[0])

    def test_destructive_rollback_in_generated_guide_is_rejected(self):
        j = new()
        w.run(j, Fixture("report"), lambda: None, passing)
        j["content"] += "\nRun " + "git reset " + "--hard HEAD~1"
        self.assertFalse(w.verify(j)[0])

    def test_normalize_only_document_headings(self):
        src = "## Checklist\n### Before\n~~~\n## Code sample\n~~~\n### After"
        self.assertEqual(
            w.normalize_report(src),
            "# Checklist\n## Before\n~~~\n## Code sample\n~~~\n## After\n",
        )
        self.assertEqual(w.normalize_report("## A\n## B"), "## A\n## B")

    def test_document_heading_and_task_remain_in_the_same_section(self):
        doc = "# Launch\n## Before\n### Back up\n## After\n- Check the site"
        self.assertTrue(w.contains_requirement(doc, "Before: Back up"))
        self.assertFalse(w.contains_requirement(doc, "After: Back up"))
        self.assertTrue(w.contains_requirement(doc, "After：Check the site"))
        self.assertFalse(w.contains_requirement(doc, "Before：Check the site"))

    def test_protect_offline_source(self):
        for text in (
            "<img src='https://example.org'>",
            "<script>fetch('/')</script>",
            '<meta http-equiv="refresh" content="1">',
            "<iframe></iframe>",
        ):
            with self.assertRaises(e.Invalid):
                w.protect(HTML.replace("<main>", text + "<main>"))
        self.assertEqual(w.protect(HTML), w.protect(w.protect(HTML)))

    def test_incomplete_browser_matrix_is_not_success(self):
        with self.assertRaisesRegex(e.Invalid, "incomplete"):
            w.run(new(), Fixture(), lambda: None, lambda *_: [])


class JobTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.store = Store(Path(folder.name))
        self.fixture = Fixture()
        self.jobs = Jobs(
            self.store, threading.BoundedSemaphore(1), self.fixture, passing
        )
        self.addCleanup(self.jobs.close)

    def finish(self, info, status="ready"):
        end = time.monotonic() + 10
        while self.jobs.active and time.monotonic() < end:
            time.sleep(0.01)
        j = self.jobs.get(info["id"])
        self.assertEqual(j["status"], status, j.get("error"))
        return j

    def test_unique_branch_versions_and_regressions(self):
        def make(text, parent=""):
            return self.finish(self.jobs.create({"request": text, "parent": parent}))

        root = make("Make a counter")
        first = make("Add a hint", root["id"])
        branch = make("Another label", root["id"])
        last = make("Improve contrast", first["id"])
        self.assertEqual(
            [j["version"] for j in (root, first, branch, last)],
            ["1.0.0", "1.1.0", "1.2.0", "1.3.0"],
        )
        self.assertEqual(
            [r["change"] for r in last["history"]], ["Add a hint", "Improve contrast"]
        )
        self.assertEqual([c["id"] for c in w.checks(last)], ["R1", "R2", "G1", "G2"])
        self.assertEqual(len(last["runs"][-1]["results"]), 8)
        self.assertEqual(self.jobs.download(root["id"], False)[0], w.file_bytes(root))
        self.assertNotIn("baseline", self.jobs.public(last))
        self.assertNotIn(self.fixture.ident, json.dumps(self.jobs.overview()))

    def test_user_allows_one_more_repair_and_method_feedback(self):
        self.jobs.runner = failed
        j = self.finish(self.jobs.create({"request": "Counter"}), "failed")
        self.assertEqual(j["error"], "repair_limit")
        workspace = self.store.overview()
        self.jobs.overview(workspace)
        self.assertGreater(workspace["failures"][390], 0)
        self.jobs.runner = passing
        result = self.finish(
            self.jobs.action(j["id"], {"action": "resume", "revision": j["revision"]})
        )
        self.assertEqual(result["version"], j["version"])
        self.assertEqual(len(result["repairs"]), 3)

    def test_stop_restart_conflict_and_resume(self):
        wait = threading.Event()
        started = threading.Event()

        def connect(provider):
            started.set()
            wait.wait(5)
            return self.fixture

        with patch.object(self.fixture, "connect", side_effect=connect):
            job = self.jobs.create({"request": "Counter"})
            self.assertTrue(started.wait(4))
            other = Jobs(
                self.store, threading.BoundedSemaphore(1), self.fixture, passing
            )
            self.assertEqual(other.overview()[0]["status"], "interrupted")
            with self.assertRaisesRegex(e.Invalid, "job_busy"):
                self.jobs.create({"request": "Wait"})
            self.jobs.action(job["id"], {"action": "stop"})
            wait.set()
            j = self.finish(job, "stopped")
        with self.assertRaises(Conflict):
            self.jobs.action(j["id"], {"action": "resume", "revision": 0})
        with self.assertRaisesRegex(e.Invalid, "provider_change"):
            self.jobs.action(
                j["id"],
                {
                    "action": "resume",
                    "revision": j["revision"],
                    "provider": "claude",
                    "external": True,
                },
            )
        self.finish(
            self.jobs.action(j["id"], {"action": "resume", "revision": j["revision"]})
        )

    def test_provider_diagnostics_stay_private(self):
        with patch.object(
            self.fixture, "connect", side_effect=OSError("private diagnostic")
        ):
            j = self.finish(self.jobs.create({"request": "Test"}), "failed")
        self.assertNotIn("private diagnostic", json.dumps(j))
        self.assertEqual(j["error"], "interrupted")
        with self.assertRaises(e.Invalid):
            self.jobs.download(j["id"], True)

    def test_never_send_without_consent_or_persist_detected_secrets(self):
        with self.assertRaisesRegex(e.Invalid, "external"):
            self.jobs.create({"request": "Test", "provider": "claude"})
        with self.assertRaisesRegex(e.Invalid, "credential"):
            self.jobs.create({"request": "sk-" + "a" * 32})
        self.assertFalse(self.jobs.overview())
        self.assertFalse(self.fixture.calls)


class ProviderTests(unittest.TestCase):
    def test_credentials_and_child_environment(self):
        for s in (
            {"api_key": "x" * 12},
            ["Bearer " + "y" * 24],
            "ghp_" + "z" * 35,
            "密码=" + "x" * 12,
        ):
            with self.assertRaisesRegex(e.Invalid, "credential"):
                check_private(s)
        with patch.dict(os.environ, {"FAKE_API_KEY": "dummy", "NODE_OPTIONS": "dummy"}):
            self.assertNotIn("FAKE_API_KEY", minimal_env())
            self.assertNotIn("NODE_OPTIONS", minimal_env())

    @patch("studio.providers.cli_command", return_value=["fixture"])
    @patch("studio.providers.http")
    def test_local_discovery_filters_cloud_and_returns_only_provider(self, http, cmd):
        http.side_effect = [
            {
                "models": [
                    {"name": "private", "remote_model": "external"},
                    {"name": "cloud"},
                ]
            },
            {"data": [{"id": "test-embedding"}, {"id": "local-fixture"}]},
        ]
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(providers.Providers, "find_exe", return_value=None),
        ):
            p = providers.Providers(folder)
            self.assertEqual(p.detect(), ["lmstudio", "claude"])
        self.assertEqual(
            [c.args[0] for c in http.call_args_list],
            ["11434/api/tags", "1234/v1/models"],
        )

    @patch("studio.providers.http")
    def test_model_rejects_secret_responses_and_bad_shapes(self, http):
        model = providers.Model("lmstudio", "test-identifier")
        for output in ("sk-" + "a" * 30, '{"wrong":1}', model.name):
            http.return_value = {"choices": [{"message": {"content": output}}]}
            with self.assertRaises(e.Invalid):
                model.ask("task", {}, w.shape(title=str))
        http.return_value = {"choices": [{"message": {"content": '{"title":"ok"}'}}]}
        self.assertEqual(model.ask("task", {}, w.shape(title=str)), {"title": "ok"})

    @patch("studio.providers.cli_command", return_value=["fixture"])
    @patch("studio.providers.subprocess.run")
    def test_cli_receives_data_on_stdin_without_tools(self, run, cmd):
        run.return_value.returncode = 0
        run.return_value.stdout = b"done"
        self.assertEqual(providers.invoke_cli("synthetic input"), "done")
        args = run.call_args.args[0]
        for flag in (
            "--no-session-persistence",
            "--strict-mcp-config",
            "--safe-mode",
            "--disable-slash-commands",
        ):
            self.assertIn(flag, args)
        self.assertEqual(args[args.index("--tools") + 1], "")
        self.assertNotIn("synthetic input", args)
        self.assertEqual(run.call_args.kwargs["input"], b"synthetic input")
