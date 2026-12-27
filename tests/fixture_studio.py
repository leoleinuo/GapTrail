"""Start the real service with deterministic offline sessions for browser tests."""

import runpy
import sys
from pathlib import Path
from unittest.mock import patch

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from test_auto import Fixture

if __name__ == "__main__":
    with patch("studio.jobs.Providers", return_value=Fixture(broken=True)):
        runpy.run_path(str(root / "studio.py"), run_name="__main__")
