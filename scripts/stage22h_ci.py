"""Stage 22h: show test coverage on every CI run (job summary + downloadable HTML report) and keep it from sliding.

Idempotent. Run from the repo root: python scripts/stage22h_ci.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CI = ROOT / ".github" / "workflows" / "ci.yml"
OLD = """      - name: Unit tests (pytest, with coverage)
        run: pytest --cov=incident_agent --cov-report=term-missing
"""
NEW = """      - name: Unit tests (pytest, with coverage)
        # Fails below the floor so coverage cannot slide unnoticed. Raise the floor when coverage rises.
        run: pytest --cov=incident_agent --cov-report=term-missing --cov-report=json --cov-report=html --cov-fail-under=95

      - name: Coverage summary (shown on the run page)
        if: always() && hashFiles('coverage.json') != ''
        run: python scripts/coverage_summary.py coverage.json >> "$GITHUB_STEP_SUMMARY"

      - name: Upload HTML coverage report
        if: always() && matrix.python-version == '3.12'
        uses: actions/upload-artifact@v4
        with:
          name: coverage-html
          path: htmlcov/
          retention-days: 30
"""  # noqa: E501 - one YAML line is longer than the Python limit


def main() -> int:
    text = CI.read_text(encoding="utf-8")
    if "coverage_summary.py" in text:
        print("ci.yml already updated")
        return 0
    if OLD not in text:
        print("ci.yml: the pytest step was not found in its usual form; nothing changed", file=sys.stderr)
        return 1
    CI.write_text(text.replace(OLD, NEW, 1), encoding="utf-8")
    gi = ROOT / ".gitignore"
    ignore = gi.read_text(encoding="utf-8") if gi.is_file() else ""
    add = [p for p in ("htmlcov/", "coverage.json", ".coverage") if p not in ignore.split()]
    if add:
        gi.write_text(ignore.rstrip("\n") + "\n" + "\n".join(add) + "\n", encoding="utf-8")
    print("ci.yml updated: coverage summary, HTML artifact and a 95% floor")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
