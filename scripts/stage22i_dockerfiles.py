"""Stage 22i: keep the container images at Debian's current security patch level.

Trivy (HIGH, fixed-only) flagged OpenSSL 3.5.9 in both images while 3.5.10 was available. Instead of naming one more
package each time, apply every available patch while the image is built. Idempotent; run from the repo root.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD = "    && apt-get install -y --no-install-recommends --only-upgrade zlib1g libzstd1 \\\n"
NEW = "    && apt-get upgrade -y --no-install-recommends \\\n"
OLD_HINT = "# hadolint ignore=DL3008\n"
NEW_HINT = "# hadolint ignore=DL3005\n"
NOTE = (
    "# Patch level: apply every security fix Debian has published since the base image was built (Trivy flagged\n"
    "# OpenSSL, zlib and zstd in turn). DL3005 is ignored on purpose: a hand-kept package list goes stale with the\n"
    "# next CVE.\n"
)


def patch(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    if "apt-get upgrade -y" in text:
        return "already patched"
    if OLD not in text or OLD_HINT not in text:
        return "UNEXPECTED CONTENT, nothing changed"
    text = text.replace(OLD, NEW, 1).replace(OLD_HINT, NOTE + NEW_HINT, 1)
    text = text.replace(
        "--only-upgrade changes already-installed packages and adds nothing, so a version pin\n"
        "# (DL3008) would only go stale.",
        "Upgrading changes already-installed packages and adds nothing, so no version pin is needed.\n#",
    )
    path.write_text(text, encoding="utf-8")
    return "patched"


def main() -> int:
    bad = 0
    for rel in ("docker/sandbox/Dockerfile", "deploy/Dockerfile"):
        result = patch(ROOT / rel)
        print(f"{rel}: {result}")
        bad += result.startswith("UNEXPECTED")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
