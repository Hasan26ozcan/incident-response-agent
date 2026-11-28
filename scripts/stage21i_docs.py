# ruff: noqa: E501
"""Append the Stage 21i changelog entry and checkpoint row (idempotent)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENTRY = """
## [Stage 21i] — OpenRouter provider and campaign — 2026-11-28
### Added
- `openrouter` provider (key from `OPENROUTER_API_KEY` only, paced), `openrouter` measurement campaign, `scripts/check_provider.py`, `docs/OPENROUTER_VSCODE.md`.
"""
ROW = "| 29 | 2026-11-28 | Stage 21i OpenRouter provider + campaign | stage21i-patch.zip | measure tests 33, ruff/mypy clean |\n"
log = ROOT / "CHANGELOG.md"
if log.exists() and "[Stage 21i]" not in log.read_text(encoding="utf-8"):
    log.write_text(log.read_text(encoding="utf-8").rstrip("\n") + "\n" + ENTRY, encoding="utf-8")
    print("updated CHANGELOG.md")
cp = ROOT / "docs" / "CHECKPOINTS.md"
if cp.exists() and "Stage 21i" not in cp.read_text(encoding="utf-8"):
    cp.write_text(cp.read_text(encoding="utf-8").rstrip("\n") + "\n" + ROW, encoding="utf-8")
    print("updated docs/CHECKPOINTS.md")
