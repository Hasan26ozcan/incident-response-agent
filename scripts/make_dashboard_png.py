"""Screenshot of the service dashboard with two real runs.

Needs Playwright: pip install playwright, then playwright install chromium.

    python scripts/make_dashboard_png.py        # writes docs/dashboard.png

Starts the service on a loopback port in assist mode with a scripted model, submits one safe and one risky incident
through the page itself, and captures what the page shows. The model is scripted (canned answers).
"""

from __future__ import annotations

import importlib.util
import sys
import tempfile
from collections import deque
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "dashboard.png"

spec = importlib.util.spec_from_file_location("demo_service", ROOT / "scripts" / "demo_service.py")
ds = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
sys.modules["demo_service"] = ds
spec.loader.exec_module(ds)  # type: ignore[union-attr]


def main() -> int:
    root = Path(tempfile.mkdtemp(prefix="incident-svc-demo-"))
    tokens = ds.TokenStore(root / "tokens.json")
    token = tokens.add("ops", ["read", "submit"])
    order = deque(["LAB-003", "LAB-004"])
    backend = ds.RecordingBackend()
    svc = ds.Service(
        ds.ServiceConfig(
            root=root,
            mode="assist",
            client_factory=lambda: ds.scripted(order.popleft()),
            backend_factory=lambda: backend,
            control_interval=0.05,
        )
    )
    srv = ds.make_server(svc, tokens, "127.0.0.1", 0)
    port = srv.server_address[1]
    svc.start()
    ds.threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--no-sandbox"])
            page = browser.new_page(viewport={"width": 1000, "height": 640}, device_scale_factor=2)
            page.goto(f"http://127.0.0.1:{port}/")
            page.fill("#tok", token)
            page.click("#go")
            for iid, status in (("LAB-003", "completed"), ("LAB-004", "waiting")):
                page.fill("#inc", iid)
                page.click("#sub")
                page.wait_for_selector(f"#rows tr:has-text('{iid}'):has-text('{status}')", timeout=60000)
            page.click("#rows tr:has-text('LAB-004') td:first-child")
            for _ in range(100):  # the page's CSP forbids eval, so poll instead of wait_for_function
                if len(page.text_content("#detail") or "") > 40:
                    break
                page.wait_for_timeout(100)
            OUT.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(OUT), clip={"x": 0, "y": 0, "width": 1000, "height": 1010}, full_page=True)
            browser.close()
    finally:
        srv.shutdown()
        srv.server_close()
        svc.stop()
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
