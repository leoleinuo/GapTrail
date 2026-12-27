"""Launch GapTrail Studio on loopback. Project data defaults to .gaptrail beside this file."""

import argparse
import json
import os
import re
import secrets
import subprocess
import sys
import webbrowser
from contextlib import nullcontext
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import BoundedSemaphore, Timer

from studio import VERSION, assist, upgrade
from studio import engine as e
from studio.jobs import Jobs
from studio.store import Conflict, Store, dump, package

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "studio/static"


def research():
    html = (ROOT / "docs/index.html").read_text(encoding="utf-8")
    anchor = "    $('copy').onclick = () => copy(report(g ? [g] : [], true));"
    bridge = """
    const create=document.createElement('button');
    create.className='primary';
    create.textContent=t('带入研发工作台 →','Start project →');
    create.onclick=()=>{
      sessionStorage.setItem('gaptrail-research',JSON.stringify({
        idea:queryLabel()+(g?' / '+title(g):''),
        brief:report(g?[g]:[],true).slice(0,60000)
      }));
      location.assign('/#new');
    };
    $('copy').insertAdjacentElement('afterend',create);
    const makeTool=document.createElement('button');
    makeTool.id='researchApp';
    makeTool.className='secondary';
    makeTool.textContent=t('用 AI 做网页工具','Draft a web app request');
    makeTool.onclick=()=>{
      const idea=queryLabel()+(g?' / '+title(g):'');
      const request=t('做一个解决以下需求的离线单页工具。','Build an offline single-page tool for this need. ')+idea+
        t('\\n以下为待核实的调研摘录，仅供参考。\\n','\\nUnverified research for context only.\\n')+
        report(g?[g]:[],true).slice(0,1800);
      sessionStorage.setItem('gaptrail-app-draft',request.slice(0,4000));
      location.assign('/#auto');
    };
    create.insertAdjacentElement('afterend',makeTool);"""
    if anchor not in html:
        raise RuntimeError("Missing research integration point")
    return html.replace(anchor, anchor + bridge).replace(
        "<nav>",
        '<nav><a href="/" class="secondary" style="padding:9px;border-radius:8px">← Studio</a>',
        1,
    )


class Handler(BaseHTTPRequestHandler):
    server_version = f"GapTrailStudio/{VERSION}"

    def reply(self, content, mime="application/json; charset=utf-8", code=200, file=""):
        if isinstance(content, (list, dict)):
            content = dump(content)
        if isinstance(content, str):
            content = content.encode()
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        if self.path != "/research":
            self.send_header(
                "Content-Security-Policy",
                "default-src 'none'; base-uri 'none'; frame-ancestors 'none'; "
                "script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; connect-src 'self'; "
                "frame-src 'self' about:; img-src 'self' data:; form-action 'none'; object-src 'none'",
            )
        if file:
            self.send_header(
                "Content-Disposition", 'attachment; filename="' + file + '"'
            )
        self.end_headers()
        self.wfile.write(content)

    def handle_request(self, post=False):
        try:
            if post and self.path != "/api/studio-update":
                with self.server.updater.writing():
                    self.dispatch(post)
            else:
                self.dispatch(post)
        except Conflict:
            self.reply({"error": "conflict"}, code=409)
        except e.Invalid as ex:
            self.reply({"error": str(ex)}, code=422)
        except KeyError:
            self.reply({"error": "missing"}, code=404)
        except (ValueError, TypeError, UnicodeError):
            self.reply({"error": "invalid"}, code=400)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass
        except Exception:  # noqa: BLE001 - return a generic error at the HTTP boundary
            self.reply({"error": "internal"}, code=500)

    def dispatch(self, post):
        host = "127.0.0.1:" + str(self.server.server_port)
        if self.headers.get("Host") != host:
            return self.reply({"error": "host"}, code=403)
        path = self.path
        if not post:
            if path == "/":
                html = (STATIC / "index.html").read_text(encoding="utf-8")
                return self.reply(
                    html.replace("@@key@@", self.server.key).replace(
                        "@@version@@", VERSION
                    ),
                    "text/html; charset=utf-8",
                )
            if path == "/research":
                return self.reply(research(), "text/html; charset=utf-8")
            if path in ("/app.js", "/auto.js", "/updates.js", "/style.css"):
                return self.reply(
                    (STATIC / path[1:]).read_bytes(),
                    "text/javascript; charset=utf-8"
                    if path.endswith("js")
                    else "text/css; charset=utf-8",
                )
            if path == "/favicon.ico":
                return self.reply(b"", "image/x-icon", 204)
        if not secrets.compare_digest(
            self.headers.get("X-Studio-Key", ""), self.server.key
        ):
            return self.reply({"error": "key"}, code=403)
        store = self.server.store
        jobs = self.server.jobs
        parts = path.split("/")
        if post:
            if (
                self.headers.get("Origin") != "http://" + host
                or self.headers.get_content_type() != "application/json"
            ):
                return self.reply({"error": "origin"}, code=403)
            length = int(self.headers.get("Content-Length", "0"))
            e.require(0 < length <= 2500000, "size")
            req = json.loads(self.rfile.read(length), parse_constant=lambda _: None)
            e.require(isinstance(req, dict), "invalid")
            if path == "/api/studio-update":
                if req.get("action") == "check" and set(req) == {"action"}:
                    return self.reply(self.server.updater.check())
                if req.get("action") == "install" and set(req) == {
                    "action",
                    "ticket",
                    "version",
                }:
                    return self.reply(self.server.updater.start(req))
                raise e.Invalid("invalid")
            if path == "/api/jobs":
                return self.reply(jobs.create(req))
            if re.fullmatch(r"/api/jobs/[a-f0-9]{16}", path):
                return self.reply(jobs.action(parts[3], req))
            if path == "/api/projects":
                return self.reply(store.new(req))
            if path == "/api/method":
                return self.reply(store.configure(req))
            if path == "/api/updates":
                return self.reply(store.updates(automatic=req.get("automatic") is True))
            if re.fullmatch(r"/api/p/[a-f0-9]{16}", path):
                data = req.get("data", {})
                e.require(isinstance(data, dict), "invalid")
                action = req.get("action")
                if action == "suggest":
                    p = store.get(parts[3])
                    if p["revision"] != req.get("revision"):
                        raise Conflict()
                    return self.reply(
                        assist.proposal(p, data.get("model"), data.get("hint", ""))
                    )
                if action == "test":
                    if not self.server.slot.acquire(blocking=False):
                        raise e.Invalid("busy")
                    try:
                        result = store.change(
                            parts[3], req.get("revision"), action, data
                        )
                    finally:
                        self.server.slot.release()
                else:
                    result = store.change(parts[3], req.get("revision"), action, data)
                return self.reply(result)
        elif path == "/api/studio-update":
            return self.reply(self.server.updater.status())
        elif path == "/api/providers":
            return self.reply({"available": jobs.providers.detect()})
        elif re.fullmatch(r"/api/jobs/[a-f0-9]{16}(/(product|bundle))?", path):
            if len(parts) == 4:
                return self.reply(jobs.public(jobs.get(parts[3])))
            body, mime, filename = jobs.download(parts[3], parts[4] == "bundle")
            return self.reply(body, mime, file=filename)
        elif path == "/api/models":
            return self.reply({"models": assist.models()})
        elif path == "/api/overview":
            overview = store.overview()
            overview["jobs"] = jobs.overview(overview)
            update = self.server.updater.status()
            if update["phase"] in upgrade.ACTIVE:
                overview["upgrade"] = update
            return self.reply(overview)
        elif re.fullmatch(
            r"/api/p/[a-f0-9]{16}(/(package|release/[0-9.]+|source/[0-9]+))?", path
        ):
            pid = parts[3]
            if len(parts) == 4:
                return self.reply(store.get(pid))
            if parts[4] == "source":
                return self.reply({"source": store.source(pid, int(parts[5]))})
            tag = parts[5] if len(parts) == 6 else ""
            p = store.get(pid, tag)
            return self.reply(
                package(p, bool(tag)),
                "application/zip",
                file=f"GapTrail-{pid[:6]}-{tag or 'workspace'}.zip",
            )
        return self.reply({"error": "missing"}, code=404)

    def do_POST(self):
        self.handle_request(True)

    def do_GET(self):
        self.handle_request(False)


def serve(folder, port=0):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.key = secrets.token_urlsafe(32)
    server.slot = BoundedSemaphore(1)
    server.store = Store(folder)
    server.jobs = Jobs(server.store, server.slot)
    server.updater = upgrade.Updater(server)
    return server


def run(args):
    with serve(args.data, args.port) as server:
        home = f"http://127.0.0.1:{server.server_port}/"
        print(f"GapTrail Studio {VERSION} {home}", flush=True)
        print("Local database", server.store.path, flush=True)
        if not args.no_open:
            Timer(0.4, lambda: webbrowser.open(home)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.jobs.close()
    return server.updater.child


def main():
    if (
        "--this-version" not in sys.argv
        and not any(s == "--data" or s.startswith("--data=") for s in sys.argv[1:])
        and not os.getenv("GAPTRAIL_HOME")
        and (ROOT / "release.json").is_file()
    ):
        target = upgrade.next_install(ROOT)
        if target != ROOT:
            return subprocess.call(
                [*upgrade.command(target), *sys.argv[1:]], cwd=target
            )
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument(
        "--version", action="version", version=f"GapTrail Studio {VERSION}"
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=Path(os.getenv("GAPTRAIL_HOME") or ROOT / ".gaptrail"),
    )
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--no-open", action="store_true")
    parser.add_argument(
        "--this-version",
        action="store_true",
        help="Start this installation and its original data, ignoring any upgrade.",
    )
    args = parser.parse_args()
    lease = (
        upgrade.workspace(args.data)
        if (ROOT / "release.json").is_file()
        else nullcontext()
    )
    try:
        with lease:
            child = run(args)
    except upgrade.UpdateError:
        print(
            "GapTrail Studio is already running in this workspace. 请使用已打开的工作台。",
            flush=True,
        )
        return 1
    return child.wait() if child else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        pass
