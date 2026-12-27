"""Reduce credential exposure across model calls, browser tests and exports."""

import os
import re

from . import engine as e

PRIVATE = re.compile(
    r"(?i)(?:\b(?:sk|rk|pk)-(?:proj-|ant-)?[\w-]{16,}|gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[\w]{20,}|"
    r"-----BEGIN [ A-Z]*PRIVATE KEY-----|\bbearer\s+[\w.\-+/=]{12,}|"
    r"(?:password|passwd|client[_ -]?secret|api[_ -]?key|access[_ -]?token|auth[_ -]?token|密码|密钥)[\"']?\s*[:=：]\s*[\"']?[^\s\"'<>]{6,})"
)


def check_private(value):
    if isinstance(value, dict):
        for key, item in value.items():
            check_private(key)
            if isinstance(item, str):
                check_private(str(key) + "=" + item)
            else:
                check_private(item)
    elif isinstance(value, list):
        for part in value:
            check_private(part)
    elif isinstance(value, str):
        e.require(not PRIVATE.search(value), "credential")


def minimal_env():
    safe = [
        "SYSTEMROOT",
        "WINDIR",
        "APPDATA",
        "LOCALAPPDATA",
        "USERPROFILE",
        "HOMEDRIVE",
        "HOMEPATH",
        "PATH",
        "HOME",
        "TMP",
        "TEMP",
        "TMPDIR",
        "COMSPEC",
        "PROCESSOR_ARCHITECTURE",
        "PROGRAMDATA",
        "PROGRAMFILES",
        "PROGRAMFILES(X86)",
        "LD_LIBRARY_PATH",
        "LANG",
        "LC_ALL",
    ]
    return {k: v for k, v in os.environ.items() if k.upper() in safe}
