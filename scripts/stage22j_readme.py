"""Stage 22j: show the demo GIF in the README. Idempotent. Run from the repo root."""

from __future__ import annotations

import sys
from pathlib import Path

README = Path(__file__).resolve().parent.parent / "README.md"
ANCHOR = "### 0. See it work in one command\n"
GIF = (
    "![Offline demo: a safe incident, a risky fix refused in shadow mode, assist mode waiting for a human, "
    "the security suite](./docs/demo.gif)\n\n"
)


def main() -> int:
    text = README.read_text(encoding="utf-8")
    if "docs/demo.gif" in text:
        print("README already shows the GIF")
        return 0
    if ANCHOR not in text:
        print("README: anchor '### 0. See it work in one command' not found; nothing changed", file=sys.stderr)
        return 1
    README.write_text(text.replace(ANCHOR, ANCHOR + "\n" + GIF, 1), encoding="utf-8")
    print("README updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
