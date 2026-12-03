"""Release readiness check: python scripts/release_check.py [--tag v1.0.0]

Read-only. Fails (exit 1) when something that should be true before tagging is not.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*a: str) -> str:
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout.strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="v1.0.0")
    a = ap.parse_args()
    results: list[tuple[bool, str]] = []

    def check(ok: bool, msg: str) -> None:
        results.append((ok, msg))

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    check("DIAGRAM-SLOT" not in readme, "README has no unfilled DIAGRAM-SLOT")
    for d in ("overview", "pipeline"):
        p = ROOT / "docs" / "architecture" / f"{d}.svg"
        check(p.is_file() and p.stat().st_size > 1000, f"diagram present: docs/architecture/{d}.svg")
    notes = ROOT / "docs" / f"RELEASE_NOTES_{a.tag}.md"
    txt = notes.read_text(encoding="utf-8") if notes.is_file() else ""
    check(bool(txt), f"release notes exist: {notes.name}")
    check(
        "DRAFT" not in txt and "Replace with the report output" not in txt,
        "release notes are final (no DRAFT / placeholder)",
    )
    meas = ROOT / "docs" / "MEASUREMENTS.md"
    rows = (
        [ln for ln in meas.read_text(encoding="utf-8").splitlines() if ln.startswith("| ") and "gpt-oss" in ln]
        if meas.is_file()
        else []
    )
    check(len(rows) >= 4, f"MEASUREMENTS.md has at least 4 real-model rows (found {len(rows)})")
    check(not git("status", "--porcelain"), "git working tree is clean")
    check(not git("ls-files", ".env"), ".env is not tracked")
    check(a.tag not in git("tag", "--list", a.tag).split(), f"tag {a.tag} does not exist yet")
    for ok, msg in results:
        print(("PASS  " if ok else "FAIL  ") + msg)
    bad = sum(1 for ok, _ in results if not ok)
    print(f"\n{'READY to tag ' + a.tag if not bad else str(bad) + ' check(s) failing, do not tag yet'}")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
