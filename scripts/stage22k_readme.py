"""Stage 22k: show the approval-flow GIF and the dashboard screenshot in the README.

Idempotent; run from the repo root.
"""

from __future__ import annotations

import sys
from pathlib import Path

README = Path(__file__).resolve().parent.parent / "README.md"
ANCHOR = "### 1. Without any API key (offline)"
BLOCK = """**Human approval, end to end.** A real service on a loopback port, a risky rollback parked until a person
approves it. The service is stopped and restarted while the request is open; the approval is refused with a service
token and with the wrong command fingerprint; the action is applied exactly once and a replay is refused. (Scripted
model: this shows the safety machinery, not model quality.) Re-run it with `python scripts/demo_service.py`.

![Approval over HTTP: restart-safe, sealed, applied exactly once](./docs/demo-approval.gif)

**The dashboard** with two runs: a safe incident that completed, and a risky fix waiting for a human.

![Dashboard: one completed run, one run waiting for approval](./docs/dashboard.png)

"""


def main() -> int:
    text = README.read_text(encoding="utf-8")
    if "demo-approval.gif" in text:
        print("README already updated")
        return 0
    if ANCHOR not in text:
        print(f"README: anchor '{ANCHOR}' not found; nothing changed", file=sys.stderr)
        return 1
    README.write_text(text.replace(ANCHOR, BLOCK + ANCHOR, 1), encoding="utf-8")
    print("README updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
