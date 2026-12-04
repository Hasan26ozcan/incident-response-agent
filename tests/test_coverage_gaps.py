"""Small entry points and formatters that had no test: they are what a user touches first."""

from __future__ import annotations

import runpy
import sys

import pytest

from incident_agent.observe.exporters import ExporterUnavailable, OtelSink
from incident_agent.prompts import builder
from incident_agent.prompts.system_prompt import SYSTEM_PROMPT_TEMPLATE, get_system_prompt
from incident_agent.schemas.vector_search import HybridSearchResult, SearchHit


def test_package_entry_point_runs_the_cli(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["incident_agent"])
    with pytest.raises(SystemExit) as e:
        runpy.run_module("incident_agent", run_name="__main__")
    assert e.value.code == 0 and "incident-agent v" in capsys.readouterr().out


def test_cli_unknown_command_and_missing_incident(capsys):
    from incident_agent import cli

    assert cli.main(["frobnicate"]) == 1
    assert "Unknown command" in capsys.readouterr().out
    assert cli.main(["diagnose"]) == 1
    assert "Usage: incident-agent diagnose" in capsys.readouterr().out


def test_system_prompt_accessor_returns_the_template():
    assert get_system_prompt() == SYSTEM_PROMPT_TEMPLATE


class TestPromptFormatters:
    def test_empty_inputs_have_explicit_placeholders(self):
        assert "(none)" in builder._format_evidence([])
        assert "no error logs" in builder._format_logs([])
        assert "no metric anomalies" in builder._format_metrics({})
        assert "no deploys" in builder._format_deploys([])

    def test_filled_inputs_are_listed_and_capped(self):
        assert "[log_entry] boom" in builder._format_evidence([{"source_type": "log_entry", "detail": "boom"}])
        assert builder._format_logs([f"line {i}" for i in range(50)]).count("line") == 20
        assert "cpu: anomaly at t1, t2, t3" in builder._format_metrics({"cpu": ["t1", "t2", "t3", "t4"]})
        deploys = [{"deploy_id": f"d{i}", "description": "x", "timestamp": "t"} for i in range(9)]
        assert builder._format_deploys(deploys).count("- d") == 5

    def test_custom_examples_replace_the_defaults(self):
        text = builder._format_examples(
            [{"incident_id": "INC-777", "root_cause": "rc", "confidence": 0.5, "risk_tier": "low"}]
        )
        assert "INC-777" in text and "### Example 1" in text


class TestHybridSearchSchema:
    def _hit(self, rank, inc, score):
        return SearchHit(incident_id=inc, score=score, rank=rank, ranker_source="test")

    def test_negative_score_is_rejected(self):
        with pytest.raises(ValueError):
            self._hit(1, "INC-001", -0.1)  # the Field constraint refuses it first
        # the extra validator is a second line of defence; call it directly
        assert SearchHit.score_must_be_non_negative(0.5) == 0.5
        with pytest.raises(ValueError, match="non-negative"):
            SearchHit.score_must_be_non_negative(-0.5)

    def test_report_and_json_round_trip(self):
        r = HybridSearchResult(
            incident_id="INC-001",
            query="oom",
            agent_type="retrieval",
            bm25_results=[self._hit(1, "INC-002", 3.0)],
            dense_results=[self._hit(1, "INC-003", 0.5)],
            fused_rankings=[self._hit(1, "INC-002", 0.03), self._hit(2, "INC-009", 0.01)],
            total_results=2,
        )
        text = r.format_report()
        assert "bm25=1, dense=-" in text and "bm25=-, dense=-" in text
        assert HybridSearchResult.from_json(r.to_json()).query == "oom"
        assert r.model_dump()["incident_id"] == "INC-001"


def test_otel_sink_without_the_extra_installed_explains_how_to_get_it(monkeypatch):
    monkeypatch.setitem(sys.modules, "opentelemetry", None)  # makes "from opentelemetry import ..." raise ImportError
    with pytest.raises(ExporterUnavailable, match="pip install opentelemetry"):
        OtelSink()


def test_lab_cli_lists_scenarios(capsys):
    from incident_agent.lab.__main__ import main

    assert main(["list"]) == 0
    assert "LAB-001" in capsys.readouterr().out


def test_mcp_server_cli_rejects_an_unknown_incident(capsys):
    from incident_agent.mcp_servers.__main__ import main

    assert main(["logs", "--incident", "INC-999"]) == 2
    assert "ERROR" in capsys.readouterr().out


def test_mcp_demo_runs_end_to_end(capsys):
    from incident_agent.mcp_servers.demo import main

    assert main(["INC-001"]) == 0
    out = capsys.readouterr().out
    assert "== 1. Discovery" in out and "left the context manager" in out
    assert main(["INC-999"]) == 2


class _Result:
    def __init__(self, **kw):
        self.wiki = kw.get("wiki")
        self.wiki_error = kw.get("wiki_error", "")
        self.slack_sent = kw.get("slack_sent", False)
        self.slack_skipped = kw.get("slack_skipped", "")
        self.slack_error = kw.get("slack_error", "")
        self.ok = kw.get("ok", True)


class _Reporter:
    def __init__(self, result):
        self.result = result

    def describe(self):
        return "fake"

    def report(self, _diagnosis):
        return self.result


def test_cli_report_prints_every_outcome(monkeypatch, capsys):
    from incident_agent import cli, reporting

    class Wiki:
        action, url = "created", "file:///page"

    cases = [
        (_Result(wiki=Wiki(), slack_sent=True), 0, ["wiki:  created file:///page", "slack: sent"]),
        (
            _Result(wiki_error="disk full", slack_skipped="no webhook", ok=False),
            1,
            ["wiki:  FAILED disk full", "slack: skipped (no webhook)"],
        ),
        (_Result(slack_error="HTTP 500", ok=False), 1, ["slack: FAILED HTTP 500"]),
    ]
    for result, code, needles in cases:
        monkeypatch.setattr(reporting, "build_reporter", lambda live, r=result: _Reporter(r))
        assert cli._report(object(), live=False) == code
        out = capsys.readouterr().out
        assert all(n in out for n in needles)


def test_cli_report_config_error_is_exit_2(monkeypatch, capsys):
    from incident_agent import cli, reporting

    def boom(live):
        raise reporting.ConfigError("no webhook configured")

    monkeypatch.setattr(reporting, "build_reporter", boom)
    assert cli._report(object(), live=True) == 2
    assert "no webhook configured" in capsys.readouterr().err


class TestServiceCommandLine:
    def test_slack_sender_is_optional_and_validated(self, monkeypatch):
        from incident_agent.reporting import ConfigError
        from incident_agent.service import __main__ as sm

        monkeypatch.delenv("SLACK_WEBHOOK_URL", raising=False)
        assert sm._sender() is None
        monkeypatch.setenv("SLACK_WEBHOOK_URL", "https://hooks.slack.com/services/T000/B000/not-a-real-token")
        assert sm._sender() is not None
        monkeypatch.setenv("SLACK_WEBHOOK_URL", "http://evil.example/hook")
        with pytest.raises(ConfigError):
            sm._sender()

    def test_serve_needs_a_token_and_a_known_agent(self, tmp_path, capsys):
        from incident_agent.service import __main__ as sm
        from incident_agent.service.tokens import TokenStore

        assert sm.main(["--root", str(tmp_path), "serve"]) == 2
        assert "no API tokens yet" in capsys.readouterr().err
        TokenStore(tmp_path / "tokens.json").add("ops", ["read"])
        assert sm.main(["--root", str(tmp_path), "serve", "--agent", "nope"]) == 2
        assert "unknown agent" in capsys.readouterr().err

    def test_serve_stops_cleanly_on_ctrl_c(self, tmp_path, monkeypatch, capsys):
        from incident_agent.service import __main__ as sm
        from incident_agent.service.tokens import TokenStore

        TokenStore(tmp_path / "tokens.json").add("ops", ["read"])

        class Srv:
            closed = False

            def serve_forever(self):
                raise KeyboardInterrupt

            def server_close(self):
                Srv.closed = True

        monkeypatch.setattr(sm, "make_server", lambda *a, **k: Srv())
        assert sm.main(["--root", str(tmp_path), "serve", "--agent", "react_baseline", "--port", "0"]) == 0
        assert Srv.closed and "listening on" in capsys.readouterr().out

    def test_value_errors_become_exit_2(self, tmp_path, capsys):
        from incident_agent.service import __main__ as sm

        assert sm.main(["--root", str(tmp_path), "token", "add", "bad name!", "--scopes", "read"]) == 2
        assert "error:" in capsys.readouterr().err
