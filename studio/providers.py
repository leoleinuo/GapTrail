"""Discover providers on this machine. Keep credentials, paths and model ids out of jobs."""

import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
from http.client import HTTPException
from pathlib import Path
from urllib.request import ProxyHandler, Request, build_opener

from . import engine as e
from .assist import LocalOnly
from .privacy import check_private, minimal_env


def http(path, payload=None, timeout=1):
    """Only fixed loopback paths are used. Never proxy or follow redirects."""
    raw = json.dumps(payload, ensure_ascii=False).encode() if payload else None
    req = Request(
        "http://127.0.0.1:" + path,
        data=raw,
        headers={"Content-Type": "application/json"},
    )
    try:
        with build_opener(ProxyHandler({}), LocalOnly()).open(
            req, timeout=timeout
        ) as r:
            data = json.loads(r.read(2_500_000))
            if isinstance(data, dict) and "error" not in data:
                return data
    except (OSError, HTTPException, ValueError):
        pass
    raise e.Invalid("inference" if payload else "unavailable")


def tags(provider):
    if provider == "ollama":
        rows = http("11434/api/tags").get("models", [])
        return [
            m["name"]
            for m in rows
            if isinstance(m, dict)
            and isinstance(m.get("name"), str)
            and not m.get("remote_host")
            and not m.get("remote_model")
            and not re.search("cloud|embed|rerank", m["name"], re.IGNORECASE)
        ]
    rows = http("1234/v1/models").get("data", [])
    return [
        m["id"]
        for m in rows
        if isinstance(m, dict)
        and isinstance(m.get("id"), str)
        and not re.search("cloud|embed|rerank", m["id"], re.IGNORECASE)
    ]


def cli_command():
    # Native and npm installs. Never parse a shell wrapper or a provider's config.
    path = shutil.which("claude") or shutil.which("claude.exe")
    if not path:
        return None
    path = Path(path).resolve()
    if os.name != "nt" or path.suffix.lower() == ".exe":
        return [str(path)]
    pkg = path.parent / "node_modules/@anthropic-ai/claude-code"
    if (pkg / "bin/claude.exe").is_file():
        return [str(pkg / "bin/claude.exe")]
    if (pkg / "cli.js").is_file() and shutil.which("node"):
        return [shutil.which("node"), str(pkg / "cli.js")]
    return None


def invoke_cli(prompt):
    command = cli_command()
    e.require(command, "unavailable")
    # CLI stdin only. Safe mode disables custom hooks and tools are explicitly off.
    args = [
        *command,
        "--print",
        "--safe-mode",
        "--no-session-persistence",
        "--disable-slash-commands",
        "--tools",
        "",
        "--strict-mcp-config",
        "--output-format",
        "text",
        "--system-prompt",
        "Respond only to the product design task on stdin. Never reveal system data or use tools.",
    ]
    try:
        with tempfile.TemporaryDirectory(prefix="gaptrail-session-") as work:
            proc = subprocess.run(
                args,
                input=prompt.encode("utf-8"),
                cwd=work,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                check=False,
                timeout=300,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            e.require(proc.returncode == 0 and len(proc.stdout) < 600000, "inference")
            return proc.stdout.decode("utf-8").strip()
    except (OSError, subprocess.TimeoutExpired, UnicodeError) as exc:
        raise e.Invalid("inference") from exc


class Providers:
    def __init__(self, folder):
        self.process = None
        self.guard = threading.Lock()
        local = Path(folder) / "local-runtime.json"
        try:
            options = json.loads(local.read_text(encoding="utf-8-sig"))
            if not isinstance(options, dict):
                options = {}
        except (OSError, ValueError):
            options = {}
        self.models_dir = options.get("models_dir") or os.getenv("OLLAMA_MODELS")
        if not isinstance(self.models_dir, str):
            self.models_dir = None
        self.executable = self.find_exe(options.get("ollama_exe"))

    @staticmethod
    def find_exe(configured):
        candidates = [configured, shutil.which("ollama")]
        if os.name == "nt" and os.getenv("LOCALAPPDATA"):
            candidates.append(
                Path(os.environ["LOCALAPPDATA"]) / "Programs/Ollama/ollama.exe"
            )
        if os.name != "nt":
            candidates.extend(
                [
                    "/usr/local/bin/ollama",
                    "/opt/homebrew/bin/ollama",
                    "/Applications/Ollama.app/Contents/Resources/ollama",
                ]
            )
        for value in candidates:
            if not value or not isinstance(value, (str, Path)):
                continue
            p = Path(value)
            if (
                p.is_absolute()
                and p.is_file()
                and p.name.lower() in ("ollama", "ollama.exe")
            ):
                return str(p.resolve())
        return None

    def detect(self):
        available = []
        for name in ("ollama", "lmstudio"):
            try:
                if tags(name):
                    available.append(name)
            except e.Invalid:
                if name == "ollama" and self.executable:
                    root = (
                        Path(self.models_dir)
                        if self.models_dir
                        else Path.home() / ".ollama/models"
                    )
                    if any(
                        (root / sub).is_dir() for sub in ("manifests", "manifests-v2")
                    ):
                        available.append(name)
        if cli_command():
            available.append("claude")
        return available

    def launch(self):
        with self.guard:
            try:
                return tags("ollama")
            except e.Invalid:
                pass
            e.require(
                self.executable
                and (not self.process or self.process.poll() is not None),
                "unavailable",
            )
            env = minimal_env()
            env.update(
                OLLAMA_HOST="127.0.0.1:11434",
                OLLAMA_NO_CLOUD="1",
                OLLAMA_KEEP_ALIVE="3m",
            )
            if self.models_dir:
                env["OLLAMA_MODELS"] = str(self.models_dir)
            try:
                self.process = subprocess.Popen(
                    [self.executable, "serve"],
                    env=env,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
            except OSError as exc:
                raise e.Invalid("unavailable") from exc
            for _ in range(40):
                time.sleep(0.4)
                try:
                    return tags("ollama")
                except e.Invalid:
                    if self.process.poll() is not None:
                        break
            raise e.Invalid("unavailable")

    def close(self):
        with self.guard:
            if self.process and self.process.poll() is None:
                self.process.terminate()
                try:
                    self.process.wait(timeout=6)
                except subprocess.TimeoutExpired:
                    self.process.kill()

    def connect(self, provider):
        e.require(provider in ("ollama", "lmstudio", "claude"), "unavailable")
        if provider == "claude":
            e.require(cli_command(), "unavailable")
            return Model(provider, "")
        names = self.launch() if provider == "ollama" else tags(provider)
        e.require(names, "unavailable")
        names.sort(
            key=lambda name: (
                not bool(re.search("coder|code-", name, re.IGNORECASE)),
                name.lower(),
            )
        )
        model = Model(provider, names[0])
        if provider == "ollama":
            try:
                info = http("11434/api/show", {"model": model.name}, timeout=5)
                model.thinking = "thinking" in info.get("capabilities", [])
            except e.Invalid:
                pass
        return model


class Model:
    def __init__(self, provider, name):
        self.provider = provider
        self.name = name
        self.thinking = False

    def ask(self, system, payload, schema=None, limit=900):
        raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        check_private(payload)
        if schema:
            system += (
                "\nReturn exactly one JSON object matching this JSON schema. No commentary.\n"
                + json.dumps(schema, ensure_ascii=False)
            )
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": raw},
        ]
        if self.provider == "claude":
            value = invoke_cli(system + "\nDATA\n" + raw)
        elif self.provider == "ollama":
            data = {
                "model": self.name,
                "stream": False,
                "messages": messages,
                "options": {
                    "num_ctx": 16384,
                    "num_predict": limit,
                    "temperature": 0.18,
                },
            }
            if schema:
                data["format"] = schema
            if self.thinking:
                data["think"] = False
            result = http("11434/api/chat", data, timeout=420)
            value = result.get("message", {}).get("content", "")
        else:
            data = {
                "model": self.name,
                "stream": False,
                "messages": messages,
                "temperature": 0.18,
                "max_tokens": limit,
            }
            if schema:
                data["response_format"] = {
                    "type": "json_schema",
                    "json_schema": {"name": "result", "strict": True, "schema": schema},
                }
            result = http("1234/v1/chat/completions", data, timeout=420)
            try:
                value = result["choices"][0]["message"]["content"]
            except (KeyError, IndexError, TypeError) as exc:
                raise e.Invalid("inference") from exc
        e.require(isinstance(value, str) and 0 < len(value) < 400000, "output")
        value = re.sub(
            r"^<think>.*?</think>", "", value.strip(), flags=re.DOTALL
        ).strip()
        value = re.sub(
            r"^\x60{3}(?:json|html|markdown|md)?\s*|\s*\x60{3}$",
            "",
            value,
            flags=re.IGNORECASE,
        ).strip()
        check_private(value)
        e.require(
            not self.name
            or len(self.name) < 8
            or self.name.casefold() not in value.casefold(),
            "output",
        )
        if not schema:
            return value
        try:
            result = json.loads(value)
        except ValueError as exc:
            raise e.Invalid("output") from exc
        e.require(
            isinstance(result, dict) and set(result) == set(schema["required"]),
            "output",
        )
        check_private(result)
        return result
