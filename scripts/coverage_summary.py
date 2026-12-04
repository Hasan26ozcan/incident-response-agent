"""Turn coverage.json into a Markdown summary for the GitHub job page.

pytest --cov=incident_agent --cov-report=json
python scripts/coverage_summary.py coverage.json >> "$GITHUB_STEP_SUMMARY"
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

LOWEST = 12


def package_of(path: str) -> str:
    """src/incident_agent/service/core.py -> service ; src/incident_agent/cli.py -> (top level)."""
    parts = Path(path).parts
    if "incident_agent" in parts:
        rest = parts[parts.index("incident_agent") + 1 :]
        if len(rest) > 1:
            return rest[0]
    return "(top level)"


def render(data: dict[str, Any]) -> str:
    totals = data["totals"]
    files: dict[str, dict[str, Any]] = data["files"]
    by_pkg: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for path, f in files.items():
        s = f["summary"]
        row = by_pkg[package_of(path)]
        row[0] += int(s["covered_lines"])
        row[1] += int(s["num_statements"])
    lines = [
        "## Test coverage",
        "",
        f"**{totals['percent_covered']:.1f}%** of {totals['num_statements']} statements "
        f"({totals['missing_lines']} not executed by any test), line coverage.",
        "",
        "| Package | Statements | Covered |",
        "|---|---:|---:|",
    ]
    for pkg, (cov, total) in sorted(by_pkg.items(), key=lambda kv: (kv[1][0] / kv[1][1] if kv[1][1] else 1, kv[0])):
        pct = 100.0 * cov / total if total else 100.0
        lines.append(f"| {pkg} | {total} | {pct:.1f}% |")
    weak = sorted(
        ((f["summary"]["percent_covered"], p, f["summary"]["missing_lines"]) for p, f in files.items()),
        key=lambda t: (t[0], t[1]),
    )[:LOWEST]
    lines += ["", f"Lowest {len(weak)} files:", "", "| File | Covered | Missing lines |", "|---|---:|---:|"]
    lines += [f"| `{p}` | {pct:.0f}% | {miss} |" for pct, p, miss in weak]
    lines += ["", "_Line coverage says which code ran in a test, not that the behaviour is right._", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: coverage_summary.py coverage.json", file=sys.stderr)
        return 2
    try:
        data = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"cannot read {args[0]}: {exc}", file=sys.stderr)
        return 2
    print(render(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
