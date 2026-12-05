"""The GIF generator must only restyle real demo output, and mask the random temp folder."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

pytest.importorskip("PIL")
SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "make_demo_gif.py"
spec = importlib.util.spec_from_file_location("make_demo_gif", SCRIPT)
mod = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
spec.loader.exec_module(mod)  # type: ignore[union-attr]


def test_colours_follow_the_meaning_of_the_line():
    assert mod.colour("=== 1. x ====") == mod.CYAN
    assert mod.colour("  -> nothing was changed") == mod.YELLOW
    assert mod.colour("  execution : mode=dry_run status=ok") == mod.GREEN
    assert mod.colour("  diagnosis : timeouts waiting on the dependency") == mod.FG  # "waiting" alone is not a status
    assert mod.colour("  details   : <tmp>/a") == mod.DIM


def test_script_is_a_thin_wrapper_over_the_real_demo():
    text = SCRIPT.read_text(encoding="utf-8")
    assert "scripts" in text and "demo.py" in text and "incident-(?:svc-)?demo-" in text
