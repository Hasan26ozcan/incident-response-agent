# ruff: noqa: E501
"""Stage 22, step 1: add the missing checkpoint rows and the changelog entry (idempotent)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROWS = [
    ("24", "| 24 | 2026-11-22 | Stage 21d real-model measurement tooling | stage21d-patch.zip | 27 measure tests |\n"),
    (
        "25",
        "| 25 | 2026-11-23 | Stage 21e security closure (hardening default-on, sealed request chain) | stage21e-patch.zip | security 0 vulnerable |\n",
    ),
    (
        "26",
        "| 26 | 2026-11-23 | Stage 21f service layer (HTTP API, tokens, dashboard) | stage21f-patch.zip | service tests |\n",
    ),
    ("27", "| 27 | 2026-11-23 | Stage 21g whole-system acceptance | stage21g-patch.zip | acceptance PASS |\n"),
    (
        "28",
        "| 28 | 2026-11-25 | Stage 21h security and quality audit | stage21h-patch.zip | mypy strict x3, bandit 0 |\n",
    ),
    (
        "32",
        "| 32 | 2026-12-02 | Stage 22 step 1: README and ROADMAP rewritten to match reality | stage22a-patch.zip | links and commands checked |\n",
    ),
]
ENTRY = """
## [Stage 22a] — README and ROADMAP rewritten — 2026-12-02
### Changed
- `README.md` and `ROADMAP.md` now describe the real state: Stages 17-21i implemented, the first real-model measurement, the security suite result, quickstarts with and without an API key, a documentation map.
- Architecture diagram slots are marked in the README (added in the next step).
"""

cp = ROOT / "docs" / "CHECKPOINTS.md"
if cp.exists():
    text = cp.read_text(encoding="utf-8")
    added = [row for num, row in ROWS if f"| {num} |" not in text]
    if added:
        cp.write_text(text.rstrip("\n") + "\n" + "".join(added), encoding="utf-8")
        print(f"CHECKPOINTS.md: added {len(added)} row(s)")
log = ROOT / "CHANGELOG.md"
if log.exists() and "[Stage 22a]" not in log.read_text(encoding="utf-8"):
    log.write_text(log.read_text(encoding="utf-8").rstrip("\n") + "\n" + ENTRY, encoding="utf-8")
    print("CHANGELOG.md updated")
