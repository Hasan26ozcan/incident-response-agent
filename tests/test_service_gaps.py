"""Service edge cases that the socket tests do not reach: validation, queue limits, rate window, notifications."""

from __future__ import annotations

import pytest

from incident_agent.service.core import Service, ServiceConfig, _default_exists


class Clock:
    def __init__(self, t: float = 1_000_000.0) -> None:
        self.t = t

    def __call__(self) -> float:
        return self.t


def svc(tmp_path, **cfg) -> Service:
    cfg.setdefault("incident_exists", lambda _i: True)
    return Service(ServiceConfig(root=tmp_path / "svc", **cfg))


def test_bad_mode_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="mode must be one of"):
        ServiceConfig(root=tmp_path, mode="turbo")


def test_default_exists_knows_real_and_refuses_odd_ids():
    assert _default_exists("LAB-003") is True
    assert _default_exists("INC-999") is False
    assert _default_exists("../etc") is False


def test_a_full_queue_answers_429_and_counts_it(tmp_path):
    s = svc(tmp_path, max_queue=1)  # no workers started: the first job stays queued
    assert s.submit("INC-001", "ci")[0] == 202
    code, body = s.submit("INC-002", "ci")
    assert code == 429 and "queue is full" in body["error"]
    assert s.counters["rejected"] == 1 and "INC-002" not in {j["incident_id"] for j in s.jobs.values()}


def test_same_incident_while_open_is_a_duplicate_not_a_second_run(tmp_path):
    s = svc(tmp_path)
    first = s.submit("INC-001", "ci")[1]["run_id"]
    code, body = s.submit("INC-001", "ci")
    assert code == 200 and body["duplicate"] is True and body["run_id"] == first


def test_rate_window_slides_after_a_minute(tmp_path):
    clock = Clock()
    s = svc(tmp_path, rate_per_minute=1, clock=clock)
    assert s.submit("INC-001", "ci")[0] == 202
    assert s.submit("INC-002", "ci")[0] == 429  # same minute: refused
    clock.t += 61
    assert s.submit("INC-002", "ci")[0] == 202  # old hit dropped from the window


def test_drain_times_out_while_work_is_queued(tmp_path):
    s = svc(tmp_path)
    s.submit("INC-001", "ci")
    assert s.drain(timeout=0.05) is False


def test_a_failing_notification_is_counted_and_never_raised(tmp_path):
    class Boom:
        def send(self, payload):
            raise RuntimeError("slack is down")

    s = svc(tmp_path, sender=Boom())
    s._notify({"incident_id": "INC-001", "status": "completed", "summary": "ok"})
    assert s.counters["notify_failed"] == 1
    svc(tmp_path / "other")._notify({"incident_id": "INC-001", "status": "completed"})  # no sender: silent no-op


def test_stale_run_directory_is_listed_from_disk(tmp_path):
    s = svc(tmp_path)
    d = s.runs_dir / "inc-001-123456"
    d.mkdir()
    (d / "investigation.json").write_text('{"status": "completed"}', encoding="utf-8")
    body = s.list_runs()
    assert any(r["run_id"] == "inc-001-123456" and r["status"] == "completed" for r in body["runs"])


def test_decisions_outside_assist_mode_are_refused(tmp_path):
    s = svc(tmp_path)
    assert s.decide("req-1", True, "alice", "tok", "yes", "")[0] == 409
    assert s.list_requests()[1]["requests"] == []


def test_assist_mode_rejects_bad_credentials_and_unknown_requests(tmp_path):
    s = svc(tmp_path, mode="assist")
    code, _ = s.decide("not a request id!", True, "alice", "tok", "x", "")
    assert code in (404, 409, 401)
    code, body = s.decide("req-doesnotexist", True, "alice", "wrong-token", "x", "")
    assert code in (401, 404, 409), body
