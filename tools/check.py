"""Run all offline checks from a source checkout."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
for command in (
    ['node', '--check', 'web/app.js'],
    ['node', '--check', 'studio/static/app.js'],
    ['node', '--check', 'studio/static/auto.js'],
    ['node', '--check', 'studio/static/updates.js'],
    ['node', '--check', 'studio/runner.cjs'],
    ['node', '--check', 'tests/studio.e2e.cjs'],
    ['node', '--check', 'tests/update.e2e.cjs'],
    ['node', '--test', 'tests/core.test.cjs'],
    [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests'],
):
    subprocess.run(command, cwd=root, check=True)
