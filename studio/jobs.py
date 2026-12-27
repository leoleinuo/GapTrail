"""Local job journal. Only the coordinator can advance or release automated work."""

import json
import secrets
import threading

from . import engine as e
from . import workflow
from .privacy import check_private
from .providers import Providers
from .store import Conflict, dump, run_browser


class Stopped(Exception):
    pass


class Jobs:
    def __init__(self, store, slot, providers=None, runner=run_browser):
        self.store = store
        self.slot = slot
        self.providers = providers or Providers(store.path.parent)
        self.runner = runner
        self.lock = threading.RLock()
        self.active = {}
        with store.connect() as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, rev INTEGER NOT NULL, doc TEXT NOT NULL)"
            )
            db.execute(
                "CREATE TABLE IF NOT EXISTS job_versions(family TEXT PRIMARY KEY, last INTEGER NOT NULL)"
            )

    def get(self, ident):
        with self.store.connect() as db:
            row = db.execute("SELECT doc FROM jobs WHERE id=?", (ident,)).fetchone()
        if row is None:
            raise KeyError("job")
        return json.loads(row[0])

    def _write(self, j):
        j["updated"] = e.now()
        rev = j["revision"]
        j["revision"] += 1
        with self.store.connect() as db:
            if rev == 0:
                # Serialize allocations even when two windows branch from the same delivery.
                db.execute(
                    "INSERT INTO job_versions VALUES(?,0) ON CONFLICT(family) DO UPDATE SET last=last+1",
                    (j["family"],),
                )
                minor = db.execute(
                    "SELECT last FROM job_versions WHERE family=?", (j["family"],)
                ).fetchone()[0]
                j["version"] = f"1.{minor}.0"
                db.execute("INSERT INTO jobs VALUES(?,?,?)", (j["id"], 1, dump(j)))
            else:
                n = db.execute(
                    "UPDATE jobs SET doc=?,rev=? WHERE id=? AND rev=?",
                    (dump(j), j["revision"], j["id"], rev),
                ).rowcount
                if n != 1:
                    raise Conflict()

    def public(self, j, small=False):
        keys = [
            "id",
            "name",
            "step",
            "status",
            "revision",
            "updated",
            "version",
            "parent",
            "provider",
        ]
        if not small:
            keys += [
                "request",
                "feedback",
                "history",
                "regressions",
                "sessions",
                "product",
                "strategy",
                "design",
                "qa",
                "review",
                "handoff",
                "error",
                "repairs",
                "policy",
                "runs",
            ]
        out = {k: j[k] for k in keys if k in j}
        if j["status"] == "running" and j["id"] not in self.active:
            out["status"] = "interrupted"
        if j["status"] == "ready":
            out["filename"] = workflow.EXT[j["product"]["kind"]]
            out["hash"] = j["review_hash"]
            if not small and j["product"]["kind"] == "table":
                out["table"] = workflow.table_rows(j["content"])
        return out

    def overview(self, workspace=None):
        jobs = []
        with self.store.connect() as db:
            for row in db.execute("SELECT doc FROM jobs ORDER BY rowid DESC"):
                j = json.loads(row[0])
                jobs.append(self.public(j, True))
                if (
                    workspace
                    and j["policy"]["version"] == workspace["methods"][0]["version"]
                ):
                    failures = workspace["failures"]
                    for run in j["runs"][-6:]:
                        for result in run["results"]:
                            if not result["ok"] and "width" in result:
                                width = result["width"]
                                failures[width] = failures.get(width, 0) + 1
        return jobs

    def create(self, req):
        request = e.text(req.get("request"), "idea", 4000)
        check_private(request)
        parent = req.get("parent", "")
        e.require(isinstance(parent, str), "invalid")
        source = ""
        feedback = ""
        ident = secrets.token_hex(8)
        family = ident
        history = []
        regressions = []
        lang = "zh-CN" if req.get("lang") == "zh" else "en"
        if parent:
            old = self.get(parent)
            workflow.valid_release(old)
            source = old["content"]
            check_private(source)
            feedback = request
            request = old["request"]
            lang = old["language"]
            family = old["family"]
            history = [
                *old.get("history", []),
                {"version": old["version"], "change": feedback},
            ]
            if old["product"]["kind"] == "app":
                regressions = workflow.previous_cases(old)
        j = {
            "id": ident,
            "family": family,
            "history": history,
            "regressions": regressions,
            "revision": 0,
            "name": request[:64],
            "request": request,
            "language": lang,
            "status": "running",
            "step": "connect",
            "provider": req.get("provider", "ollama"),
            "runs": [],
            "repairs": [],
            "sessions": [],
            "version": "1.0.0",
            "parent": parent,
            "feedback": feedback,
            "baseline": source,
            "policy": self.store.policy() | {"accessibility": True},
            "created": e.now(),
        }
        return self.start(j, req)

    def start(self, j, req):
        provider = req.get("provider", j["provider"])
        e.require(provider in ("ollama", "lmstudio", "claude"), "unavailable")
        e.require(provider != "claude" or req.get("external") is True, "external")
        # Never switch a request from local inference to a different provider on error.
        with self.lock:
            e.require(not self.active, "job_busy")
            ident = j["id"]
            event = threading.Event()
            if j["revision"] > 0:
                e.require(provider == j["provider"], "provider_change")
            j.update(status="running", provider=provider, error="")
            self._write(j)
            self.active[ident] = event
            threading.Thread(
                target=self.worker, args=(ident, event), daemon=True
            ).start()
            return self.public(j)

    def action(self, ident, req):
        with self.lock:
            j = self.get(ident)
            if req.get("action") == "stop":
                e.require(ident in self.active, "inactive")
                self.active[ident].set()
                return {"stopping": True}
            e.require(
                req.get("action") == "resume"
                and ident not in self.active
                and j["status"] != "ready",
                "stage",
            )
            if j["revision"] != req.get("revision"):
                raise Conflict()
            if j.get("error") == "repair_limit":
                j["needs_fix"] = True
                # A user-approved extra attempt must address the most recent rejection.
                j["repairs"].append(workflow.repair_request(j))
                j["repair_budget"] = len(j["repairs"])
            elif j.get("error") == "scope":
                j.pop("product", None)
            return self.start(j, req)

    def worker(self, ident, cancel):
        j = self.get(ident)

        def save():
            with self.lock:
                if cancel.is_set():
                    raise Stopped()
                self._write(j)

        def browser(*args):
            if cancel.is_set():
                raise Stopped()
            with self.slot:
                return self.runner(*args)

        try:
            model = self.providers.connect(j["provider"])
            save()
            workflow.run(j, model, save, browser)
        except Conflict:
            pass
        except Exception as exc:  # noqa: BLE001 - do not surface provider diagnostics
            # Never return provider exceptions, raw CLI output, environment data or secrets.
            if isinstance(exc, Stopped) or cancel.is_set():
                j["status"] = "stopped"
            else:
                allowed = {
                    "unavailable",
                    "inference",
                    "output",
                    "steps",
                    "assertions",
                    "credential",
                    "scope",
                    "runner",
                    "repair_limit",
                    "unverified",
                    "incomplete",
                }
                j["status"] = "failed"
                j["error"] = (
                    str(exc)
                    if isinstance(exc, e.Invalid) and str(exc) in allowed
                    else "interrupted"
                )
            try:
                self._write(j)
            except Conflict:
                pass
        finally:
            with self.lock:
                self.active.pop(ident, None)

    def download(self, ident, archive):
        j = self.get(ident)
        workflow.valid_release(j)
        if archive:
            return (
                workflow.bundle(j),
                "application/zip",
                "GapTrail-" + ident[:6] + "-v" + j["version"] + ".zip",
            )
        file = workflow.EXT[j["product"]["kind"]]
        return workflow.file_bytes(j), "application/octet-stream", file

    def close(self):
        with self.lock:
            for event in self.active.values():
                event.set()
        self.providers.close()
