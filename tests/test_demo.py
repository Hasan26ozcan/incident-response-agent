"""The one-command demo must keep working offline and must never claim model quality."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_offline_demo_runs_and_is_honest() -> None:
    r = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "demo.py")], cwd=ROOT, capture_output=True, text=True, timeout=300
    )
    out = r.stdout
    assert r.returncode == 0, r.stderr[-800:]
    assert "scripted model" in out and "not model quality" in out
    assert "mode=dry_run" in out  # risky fix is not executed in shadow mode
    assert "status=waiting" in out  # assist mode parks the run
    assert '"vulnerable": 0' in out
