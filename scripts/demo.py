"""One-command demo: python scripts/demo.py [--live] [--incident LAB-004]

Offline (default): the whole run uses a SCRIPTED model with canned answers. That proves the plumbing
(durable run, safety classification, sandbox, approval wait, report), NOT the quality of any model.
Quality numbers come only from real runs: see docs/MEASUREMENTS.md.

--live: uses the real model configured in your local .env (free providers). Keys are read from .env only.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from incident_agent.pipeline.run import PipelineConfig, investigate  # noqa: E402


def head(n: int, text: str) -> None:
    print(f"\n=== {n}. {text} " + "=" * max(3, 70 - len(text)))


def show(inv: Any, label: str) -> None:
    d, p, e = inv.diagnosis, inv.plan, inv.execution
    print(f"{label}: status={inv.status}")
    print(f"  diagnosis : [{d.get('category')}] {d.get('service')} - {str(d.get('root_cause', ''))[:110]}")
    print(f"  plan      : {p.get('command_line')}  (risk {p.get('tier')}, verdict {p.get('verdict')})")
    if e:
        print(f"  execution : mode={e.get('mode')} status={e.get('status')} approval={e.get('approval_check')}")
        if e.get("output"):
            print(f"  output    : {e['output']}")
    else:
        print("  execution : not started, waiting for a human approval")
    print(f"  report    : {inv.summary.splitlines()[0] if inv.summary else '-'}")
    print(f"  details   : {inv.run_dir}")


def run(iid: str, mode: str, root: Path, live: bool) -> Any:
    client = None
    if not live:
        from incident_agent.acceptance import scripted

        client = scripted(iid)
    cfg = PipelineConfig(agent="llm_react", mode=mode, root=root)
    return investigate(iid, cfg, client=client)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true", help="use the real model from .env instead of the scripted one")
    ap.add_argument("--incident", default="LAB-004", help="incident with a risky fix (default LAB-004: bad deploy)")
    a = ap.parse_args()
    root = Path(tempfile.mkdtemp(prefix="incident-demo-"))
    if a.live:
        print("LIVE mode: real model from .env. Results vary and use your free quota.")
    else:
        print("OFFLINE mode: scripted model with canned answers. This shows the machinery, not model quality.")

    from incident_agent.acceptance import ROOT_CAUSES

    if a.incident not in ROOT_CAUSES:
        print(f"unknown incident {a.incident}; choose one of {', '.join(ROOT_CAUSES)}")
        return 2
    try:
        head(
            1,
            "A safe incident, handled end to end (LAB-003)"
            if a.live
            else "A safe incident, handled end to end (LAB-003, read-only fix)",
        )
        show(run("LAB-003", "shadow", root / "a", a.live), "shadow")

        head(2, f"A risky fix is NOT executed in shadow mode ({a.incident})")
        risky = run(a.incident, "shadow", root / "b", a.live)
        show(risky, "shadow")
        if risky.execution.get("mode") == "dry_run":
            print("  -> high-risk commands only ever run as a dry run here; nothing was changed.")
        else:
            print("  -> this model proposed a command the policy treated as low risk, so it ran; read the plan above.")

        head(3, f"Assist mode waits for a human ({a.incident})")
        parked = run(a.incident, "assist", root / "c", a.live)
        show(parked, "assist")
        if parked.status == "waiting":
            print("  -> the run is parked as a durable signal. It needs a sealed, single-use, command-bound approval.")
            print(
                "     The approve-and-apply-once path (also after a restart) is exercised by scripts/demo_service.py."
            )
        else:
            print("  -> this model's plan did not need an approval, so nothing was parked; read the plan above.")
    except Exception as exc:  # LLMConfigError / LLMUnavailable etc.
        print(f"\nDemo stopped: {type(exc).__name__}: {exc}")
        if a.live:
            print("Check .env (key NAMES only, never paste keys anywhere) or run without --live.")
        return 2

    head(4, "Security suite: 33 attacks against the guards")
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "PYTHONUTF8": "1"}
    r = subprocess.run(
        [sys.executable, "-m", "incident_agent.security", "attacks"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        env=env,
        encoding="utf-8",
        errors="replace",
    )
    last = [ln for ln in r.stdout.splitlines() if ln.startswith("{")]
    print("  " + (json.dumps(json.loads(last[-1])) if last else "no summary line, run it by hand"))
    print("  (1 exposed and 1 evaded attack are known and documented, see docs/STAGE21H_AUDIT.md)")

    head(5, "Next, the full proof (about a minute)")
    print("  python -m incident_agent.acceptance --quick     # must end with ACCEPTANCE PASS")
    print(f"\nRun files are in {root}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
