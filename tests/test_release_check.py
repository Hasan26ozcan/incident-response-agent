"""release_check must refuse to pass while the notes are a draft."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_release_check_blocks_draft_notes() -> None:
    notes = (ROOT / "docs" / "RELEASE_NOTES_v1.0.0.md").read_text(encoding="utf-8")
    r = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "release_check.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    if "DRAFT" in notes:
        assert r.returncode == 1
        assert "FAIL  release notes are final" in r.stdout
    assert "PASS  README has no unfilled DIAGRAM-SLOT" in r.stdout
