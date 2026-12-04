"""The coverage summary that CI prints on every run."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "coverage_summary.py"
spec = importlib.util.spec_from_file_location("coverage_summary", SCRIPT)
cs = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
spec.loader.exec_module(cs)  # type: ignore[union-attr]


def f(covered: int, total: int) -> dict:
    return {
        "summary": {
            "covered_lines": covered,
            "num_statements": total,
            "missing_lines": total - covered,
            "percent_covered": 100.0 * covered / total,
        }
    }


DATA = {
    "totals": {"percent_covered": 90.0, "num_statements": 100, "missing_lines": 10},
    "files": {
        "src/incident_agent/service/core.py": f(80, 100),
        "src/incident_agent/service/http.py": f(100, 100),
        "src/incident_agent/cli.py": f(10, 10),
    },
}


def test_packages_and_weakest_files_are_listed():
    out = cs.render(DATA)
    assert "**90.0%** of 100 statements" in out
    assert "| service | 200 | 90.0% |" in out and "| (top level) | 10 | 100.0% |" in out
    assert out.index("src/incident_agent/service/core.py") < out.index("src/incident_agent/cli.py")


def test_package_names():
    assert cs.package_of("src/incident_agent/hitl/gate.py") == "hitl"
    assert cs.package_of("src/incident_agent/__main__.py") == "(top level)"
    assert cs.package_of("elsewhere/x.py") == "(top level)"


def test_cli_reports_bad_input(tmp_path, capsys):
    assert cs.main([]) == 2
    assert cs.main([str(tmp_path / "missing.json")]) == 2
    good = tmp_path / "c.json"
    good.write_text(json.dumps(DATA), encoding="utf-8")
    assert cs.main([str(good)]) == 0
    assert "## Test coverage" in capsys.readouterr().out
