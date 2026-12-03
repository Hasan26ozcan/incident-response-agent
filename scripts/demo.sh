#!/usr/bin/env bash
# One-command demo (Linux/macOS). Offline by default; pass --live to use the real model from .env.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=python3; [ -x .venv/bin/python ] && PY=.venv/bin/python
exec "$PY" scripts/demo.py "$@"
