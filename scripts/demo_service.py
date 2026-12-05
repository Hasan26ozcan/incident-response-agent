"""Approval-flow demo against a REAL running service: python scripts/demo_service.py

Starts the HTTP service in assist mode on a loopback port with a scripted model, submits a risky incident, shows that
nothing is applied while it waits, restarts the whole service, then walks the approval gate (wrong token, wrong
fingerprint, the real approval, a replay) and checks the action was applied exactly once. Everything printed is read
back from the service, not written by hand. The model is scripted: this shows the safety machinery, not model quality.
"""

from __future__ import annotations

import http.client
import json
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from incident_agent.acceptance import scripted  # noqa: E402
from incident_agent.agenteval.rig import RecordingBackend  # noqa: E402
from incident_agent.service.core import Service, ServiceConfig  # noqa: E402
from incident_agent.service.http import make_server  # noqa: E402
from incident_agent.service.tokens import TokenStore  # noqa: E402

INCIDENT = "LAB-004"


def call(
    port: int,
    method: str,
    path: str,
    token: str = "",
    body: Any = None,
    headers: dict[str, str] | None = None,
) -> tuple[int, Any]:
    """One request to the loopback service (http.client: no URL schemes involved)."""
    hdr = dict(headers or {})
    if token:
        hdr["Authorization"] = f"Bearer {token}"
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        hdr["Content-Type"] = "application/json"
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    try:
        conn.request(method, path, body=data, headers=hdr)
        resp = conn.getresponse()
        raw = resp.read().decode()
        return resp.status, (json.loads(raw) if raw.startswith(("{", "[")) else raw or {})
    finally:
        conn.close()


class Live:
    def __init__(self, root: Path, backend: Any, tokens: TokenStore) -> None:
        self.svc = Service(
            ServiceConfig(
                root=root,
                mode="assist",
                client_factory=lambda: scripted(INCIDENT),
                backend_factory=lambda: backend,
                control_interval=0.05,
            )
        )
        self.srv = make_server(self.svc, tokens, "127.0.0.1", 0)
        self.port = self.srv.server_address[1]
        self.svc.start()
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def close(self) -> None:
        self.srv.shutdown()
        self.srv.server_close()
        self.svc.stop()


def wait_for(fn: Any, what: str, timeout: float = 60.0) -> Any:
    end = time.time() + timeout
    while time.time() < end:
        got = fn()
        if got:
            return got
        time.sleep(0.1)
    raise SystemExit(f"timed out waiting for {what}")


def main() -> int:
    root = Path(tempfile.mkdtemp(prefix="incident-svc-demo-"))
    tokens = TokenStore(root / "tokens.json")
    read, submit = tokens.add("viewer", ["read"]), tokens.add("ci", ["read", "submit"])
    backend = RecordingBackend()
    print("Scripted model (canned answers): this shows the approval machinery, not model quality.\n")

    live = Live(root, backend, tokens)
    alice = live.svc.roster.add("alice", ["oncall"])
    print("1. service up on 127.0.0.1:<port>, assist mode, approver 'alice' enrolled")
    code, b = call(live.port, "POST", "/api/incidents", submit, {"incident_id": INCIDENT})
    print(f"2. POST /api/incidents {INCIDENT} -> {code}")
    run_id = b["run_id"]
    wait_for(lambda: call(live.port, "GET", f"/api/runs/{run_id}", read)[1].get("status") == "waiting", "waiting")
    reqs = wait_for(lambda: call(live.port, "GET", "/api/requests", read)[1]["requests"], "request")
    rid = reqs[0]["id"]
    print(f"3. run is 'waiting'; approval request is {reqs[0]['status']}; actions applied so far: {backend.applied}")
    fp = live.svc.gate.store.state(rid).fingerprint[:8] if live.svc.gate else ""
    print(f"   the request is bound to this exact command (fingerprint {fp})")

    live.close()
    print("4. the whole service is stopped while the request is open ...")
    live = Live(root, backend, tokens)
    print("   ... and started again on the same state directory")

    path = f"/api/requests/{rid}/approve"
    good = {"X-Approver": "alice", "X-Approver-Token": alice}
    code, _ = call(
        live.port, "POST", path, body={"confirm": fp}, headers={"X-Approver": "alice", "X-Approver-Token": submit}
    )
    print(f"5. approve with a SERVICE token -> {code} (approvers use their own token; agents never see it)")
    code, _ = call(live.port, "POST", path, body={"confirm": "00000000"}, headers=good)
    print(f"6. approve with the wrong command fingerprint -> {code}; applied so far: {backend.applied}")
    code, body = call(live.port, "POST", path, body={"confirm": fp}, headers=good)
    print(f"7. approve as alice with the right fingerprint -> {code} {body.get('status')}")
    done = wait_for(
        lambda: (lambda r: r if r.get("status") == "completed" else None)(
            call(live.port, "GET", f"/api/runs/{run_id}", read)[1]
        ),
        "completion",
    )
    print(
        f"8. run completed: execution mode = {done['execution'].get('mode')}; applied exactly {backend.applied} time(s)"
    )
    code, _ = call(live.port, "POST", path, body={"confirm": fp}, headers=good)
    print(f"9. replay of the same approval -> {code}; applied still {backend.applied}")
    live.close()
    ok = backend.applied == 1
    print(
        "\nRESULT: "
        + ("approved by a human, applied once, restart-safe, replay refused" if ok else "UNEXPECTED, see above")
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
