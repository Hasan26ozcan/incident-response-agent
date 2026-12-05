# 044 - Approval-flow demo, dashboard screenshot (Stage 22k)

`scripts/demo_service.py` runs the assist-mode approval flow against a real service on loopback (scripted model), including a
full restart while the request is open, and doubles as a test (`tests/test_demo_service.py`). `scripts/make_demo_gif.py
--service` renders its real output as `docs/demo-approval.gif`; `scripts/make_dashboard_png.py` (Playwright, dev tool)
captures `docs/dashboard.png` from the live page. Nothing in the pictures is typed or mocked by hand.
