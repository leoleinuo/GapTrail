"""Offline lifecycle contracts. The real browser journey lives in studio.e2e.cjs."""

import io
import json
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from studio import assist
from studio import engine as e
from studio.store import Conflict, Store, package
from verify import read_release


def passing(source, suite, policy):
    return [
        {
            "id": c["id"],
            "width": w,
            "passNo": repeat + 1,
            "error": "",
            "ok": True,
            "ms": 5,
        }
        for c in suite
        for w in policy["widths"]
        for repeat in range(policy["repeat"])
    ]


def failing(source, suite, policy):
    rows = passing(source, suite, policy)
    rows[0].update(error="Incorrect days", ok=False)
    return rows


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.store = Store(self.temp.name)
        self.p = self.store.new(
            {
                "name": "Example",
                "kind": "estimate",
                "lang": "en",
                "idea": "Calculate costs",
            }
        )
        self.payload = {
            "version": "1.0.0",
            "monitor": "Track complaints",
            "notes": "Ship",
            "rollback": "Restore old build",
        }
        self.review = {"reviewer": "Reviewer", "detail": "Verified expected values"}

    def change(self, action, runner=passing, **kwargs):
        self.p = self.store.change(
            self.p["id"], self.p["revision"], action, kwargs, runner
        )

    def prepare(self):
        self.change("advance")
        self.change("advance", owner="Lee")
        self.change("advance")

    def build(self, **kwargs):
        self.change(
            "advance",
            notes="Implement the requested change",
            completed=[0, 1, 2],
            **kwargs,
        )

    def release(self, version="1.0.0"):
        self.change("test")
        self.change("accept", **self.review)
        self.change("release", **(self.payload | {"version": version}))

    def test_gates_and_budget(self):
        with self.assertRaises(e.Invalid):
            self.change("release", **self.payload)
        with self.assertRaises(e.Invalid):
            self.change("advance", cases=[])
        self.change("advance")
        with self.assertRaises(e.Invalid):
            self.change("advance", owner="Lee", budget=1)
        self.change("advance", owner="Lee")
        with self.assertRaises(e.Invalid):
            self.change("advance", cases=[{"task": "do", "steps": "click #x"}] * 3)
        self.change("advance")
        with self.assertRaises(e.Invalid):
            self.change("advance", notes="not done")
        with self.assertRaises(e.Invalid):
            self.change("save", stage=7)
        self.assertEqual(self.p, self.store.get(self.p["id"]))

    def test_draft_persistence_and_race(self):
        before = self.p
        self.change("save", actor="Updated")
        with self.assertRaises(Conflict):
            self.store.change(
                self.p["id"], before["revision"], "save", {"actor": "Lost edit"}
            )
        self.assertEqual(
            Store(self.temp.name).get(self.p["id"])["fields"]["requirements"]["actor"],
            "Updated",
        )

    def test_incomplete_run_never_passes(self):
        self.prepare()
        self.build()
        with self.assertRaises(e.Invalid):
            self.change("test", lambda *_: [])
        self.assertEqual(self.store.get(self.p["id"])["stage"], 4)
        with self.assertRaises(e.Invalid):
            self.change("accept", **self.review)
        with self.assertRaises(e.Invalid):
            self.change("release", **self.payload)

    def test_repair_loop_and_regression(self):
        self.prepare()
        self.build()
        self.change("test", failing)
        self.assertEqual(self.p["stage"], 3)
        with self.assertRaises(e.Invalid):
            self.build()
        src = self.p["fields"]["build"]["source"]
        self.build(source=src + "<!-- repaired -->")
        self.change("test")
        self.change("reject", ref="R1", steps="visible #calc", **self.review)
        self.assertEqual(len(e.pending(self.p)), 2)
        with self.assertRaises(e.Invalid):
            self.change("accept", **self.review)
        self.build(source=src + "<!-- repaired twice -->")
        self.release()
        self.assertEqual(len(self.p["runs"][-1]["results"]), 8)
        self.assertFalse(e.pending(self.p))
        self.assertEqual(self.store.source(self.p["id"], 1), src)
        self.change("feedback", detail="New iteration")
        self.prepare()
        self.assertEqual(len(e.checks(self.p)), 4)

    def test_new_revision_invalidates_review(self):
        self.prepare()
        self.build()
        self.change("test")
        self.change("accept", **self.review)
        self.change("reopen", target=0)
        self.assertIsNone(self.p["review"])
        self.assertEqual(self.p["candidate"], "")
        with self.assertRaises(e.Invalid):
            self.change("release", **self.payload)

    def test_immutable_releases_and_rollback(self):
        self.prepare()
        self.build()
        self.release()
        first = self.p
        self.change("feedback", detail="Improve the heading")
        self.prepare()
        self.build(source="<main>Revised version</main>")
        self.change("test")
        self.change("accept", **self.review)
        with self.assertRaises(e.Invalid):
            self.change("release", **self.payload)
        self.change("release", **(self.payload | {"version": "1.0.1"}))
        self.change("rollback", version="1.0.0", reason="Rollback test")
        self.assertEqual(self.p["active"], "1.0.0")
        self.assertEqual(self.store.get(first["id"], "1.0.0"), first)
        self.assertNotEqual(
            self.p["candidate"], self.store.get(first["id"], "1.0.1")["candidate"]
        )
        with ZipFile(io.BytesIO(package(first, True))) as z:
            self.assertEqual(
                e.digest(z.read("index.html").decode()), first["candidate"]
            )
            self.assertIn("PRODUCT.md", z.namelist())
            self.assertEqual(len(json.loads(z.read("checks.json"))), 3)

    def test_method_versions_pin_current_cycle(self):
        proposal = {
            "version": 1,
            "widths": [375, 768, 1440],
            "repeat": 2,
            "note": "Tablet coverage",
        }
        with self.assertRaises(e.Invalid):
            self.store.configure(proposal | {"widths": [1024]})
        self.store.configure(proposal)
        with self.assertRaises(Conflict):
            self.store.configure(proposal)
        self.prepare()
        self.build()
        self.release()
        self.assertEqual(len(self.p["runs"][-1]["results"]), 6)
        self.change("feedback", detail="Next")
        self.assertEqual(self.p["policy"]["version"], 2)
        self.assertEqual(self.store.get(self.p["id"], "1.0.0")["policy"]["version"], 1)

    @patch("studio.assist.call")
    def test_optional_model_cannot_self_approve(self, call):
        registry = {
            "models": [
                {"name": "test"},
                {"name": "cloud"},
                {"name": "external", "remote_host": "https://example.com"},
            ]
        }
        draft = {
            "actor": "Builder",
            "goal": "Plan",
            "metric": "Accurate totals",
            "scope": "Local",
            "cases": [{"title": "An example"}],
        }
        call.side_effect = [registry, {"message": {"content": json.dumps(draft)}}]
        self.assertEqual(assist.proposal(self.p, "test"), draft)
        self.assertEqual(self.p, self.store.get(self.p["id"]))
        call.side_effect = [
            registry,
            {"message": {"content": json.dumps(draft | {"stage": 7})}},
        ]
        with self.assertRaises(e.Invalid):
            assist.proposal(self.p, "test")
        call.side_effect = [registry]
        with self.assertRaises(e.Invalid):
            assist.proposal(self.p, "external")

    def test_feedback_tracks_results_and_preserves_old_scenarios(self):
        self.prepare()
        self.build()
        self.release()
        with self.assertRaises(e.Invalid):
            self.change("feedback", detail="Check", actual=-1)
        self.change("feedback", detail="Improve", actual=12, outcome="4 of 5")
        feedback = self.p["feedback"][-1]
        self.assertEqual(
            (feedback["cost"], feedback["planned"], feedback["outcome"]),
            (1200, 8, "4 of 5"),
        )
        with self.assertRaises(e.Invalid):
            self.change("save", cases=[{"title": "Only one left"}])
        draft = self.p["fields"]["requirements"]["cases"]
        labels = [{"title": "Revised " + c["title"]} for c in draft]
        self.change("advance", cases=labels)
        self.assertEqual(self.p["runs"][0]["suite"][0]["title"], draft[0]["title"])
        self.assertIn(
            "4 of 5", ZipFile(io.BytesIO(package(self.p))).read("PRODUCT.md").decode()
        )

    def test_replay_rejects_draft_tampering_and_missing_checks(self):
        self.prepare()
        self.build()
        self.release()
        with self.assertRaises(e.Invalid):
            read_release(io.BytesIO(package(self.p)))
        data = package(self.p, True)
        source, suite, policy = read_release(io.BytesIO(data))
        self.assertEqual(source, self.p["fields"]["build"]["source"])
        self.assertEqual(suite, e.checks(self.p))
        self.assertEqual(policy, self.p["policy"])
        for key, new in [
            ("index.html", b"<main>Modified</main>"),
            ("checks.json", b"[]"),
        ]:
            edited = io.BytesIO()
            with ZipFile(io.BytesIO(data)) as orig, ZipFile(edited, "w") as z:
                for name in orig.namelist():
                    z.writestr(name, new if name == key else orig.read(name))
            with self.assertRaises(e.Invalid):
                read_release(edited)

    @patch("studio.store.latest")
    def test_upstream_checks_are_opt_in_and_cached(self, latest):
        latest.return_value = {"github/spec-kit": "v1.6.0"}
        self.assertEqual(self.store.updates(automatic=True), {})
        latest.assert_not_called()
        self.store.configure(
            {
                "widths": [390, 1366],
                "version": 1,
                "repeat": 1,
                "note": "Review daily",
                "watch": True,
            }
        )
        for _ in range(2):
            self.assertEqual(self.store.updates(automatic=True), latest.return_value)
        latest.assert_called_once()
        self.assertEqual(self.store.policy()["upstream"], e.BASE["upstream"])
        self.store.updates()
        self.assertEqual(latest.call_count, 2)

    def test_command_language(self):
        for bad in (
            "run command",
            "click #button",
            "count .items -1",
            "eval 1",
            "press #submit NotAKey",
            "a > b",
        ):
            with self.assertRaises(e.Invalid):
                e.validate_steps(bad)
        e.validate_steps("fill #title A value\nclick #add\ntext #result A value")
