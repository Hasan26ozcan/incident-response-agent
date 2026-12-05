"""The approval-flow demo is also a check: it must end with exactly one applied action and refuse a replay."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_approval_demo_applies_once_and_refuses_replay() -> None:
    r = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "demo_service.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=300,
    )
    out = r.stdout
    assert r.returncode == 0, (out + r.stderr)[-800:]
    assert "approve with a SERVICE token -> 401" in out
    assert "wrong command fingerprint -> 409" in out
    assert "applied exactly 1 time(s)" in out
    assert "replay of the same approval -> 409; applied still 1" in out
    assert out.strip().endswith("replay refused")
