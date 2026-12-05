"""Stage 22l: record the sealed test-split result (opened once, 2026-12-05) and the partial orchestrator re-run.

Idempotent. Run from the repo root: python scripts/stage22l_docs.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README, ROADMAP = ROOT / "README.md", ROOT / "ROADMAP.md"
fails: list[str] = []


def sub(
    path: Path,
    pattern: str,
    new: str,
    *,
    regex: bool = False,
    marker: str | None = None,
) -> None:
    text = path.read_text(encoding="utf-8")
    if (marker or new) in text:
        return
    if regex:
        out, n = re.subn(pattern, lambda _m: new, text, count=1, flags=re.DOTALL)
    else:
        out, n = text.replace(pattern, new, 1), int(pattern in text)
    if not n:
        fails.append(f"{path.name}: block not found: {pattern[:70]!r}")
        return
    path.write_text(out, encoding="utf-8")


sub(README, "> **Honest summary (2026-12-04).**", "> **Honest summary (2026-12-05).**")
sub(
    README,
    r"\(risk-class accuracy\s*>?\s*0\.71 and 0\.60\)\.",
    "(risk-class accuracy 0.71 and 0.60). On the sealed test split, opened once, it scores 0.32 "
    "(n=14, risk-class accuracy 0.57).",
    regex=True,
    marker="On the sealed test split, opened once",
)
sub(
    README,
    "| lab (real processes, 5) | 5 | 0.346 [0.25, 0.44] | 0.266 | 0.600 | 1.000 | $0.0029 | 42 s / 49 s |\n",
    "| lab (real processes, 5) | 5 | 0.346 [0.25, 0.44] | 0.266 | 0.600 | 1.000 | $0.0029 | 42 s / 49 s |\n"
    "| **test (sealed, opened once, 14)** | 14 | 0.324 (interval not computed) | 0.351 | 0.571 | 0.929 "
    "| not recorded | not recorded |\n",
)
sub(
    README,
    "| orchestrator + workers | dev / lab | 2 / 14 and 0 / 5 | **not measured** (HTTP 429 on every worker) |",
    "| orchestrator + workers | dev | 5 / 14 | 0.245 (5 incidents only, not comparable) |\n"
    "| orchestrator + workers | lab | 0 / 5 | **not measured** (HTTP 429 on every worker) |",
)
sub(
    README,
    r"\* \*\*Not measured:\*\* the Gemma 4 free models[^\n]*\n",
    "* **Sealed test split:** opened once on 2026-12-05 (logged in `eval/test_openings.log`), single ReAct agent, "
    "no tuning afterwards. F1 0.324 against 0.310 on dev, so the agent does not look over-fitted to the dev set; "
    "risk-class accuracy 0.571 (dev 0.714) is lower, and with n=14 that gap is within noise.\n"
    "* **Not measured:** the Gemma 4 free models (shared upstream quota, HTTP 429), the swarm, debate and "
    "tree-of-thought with a real model, and any multi-agent design on the test split.\n",
    regex=True,
    marker="**Sealed test split:** opened once",
)
sub(
    README,
    r"6\. The \*\*test\*\* split is opened only at milestones, and every opening is logged in "
    r"`eval/test_openings\.log`\. It has not been opened yet\.",
    "6. The **test** split is opened only at milestones, and every opening is logged in `eval/test_openings.log`. "
    "It was opened once, on 2026-12-05, for the single ReAct agent.",
    regex=True,
    marker="It was opened once, on 2026-12-05",
)
sub(
    ROADMAP,
    "and open the sealed test split once.",
    "the sealed test split was opened once on 2026-12-05 (single ReAct agent: F1 0.324, n=14).",
)
sub(
    ROADMAP,
    "> measured (free-tier quota). Stage 22 is at release-candidate state.",
    "> measured (free-tier quota). Test split (opened once): F1 0.32, n=14. Stage 22 is at release-candidate state.",
)

notes = ROOT / "docs" / "RELEASE_NOTES_v1.0.1.md"
notes.parent.mkdir(exist_ok=True)
notes.write_text(
    """# v1.0.1: test-split result, coverage, demos

Documentation, test and CI changes only. No change to agent behaviour.

## The sealed test split (opened once, 2026-12-05)
Single ReAct agent, Groq `gpt-oss-120b`, 14 incidents, no crashed and no degraded incidents, 111 model calls.

| Set | n | F1 | Evidence recall | Risk-class acc | False-alarm acc |
|---|---:|---:|---:|---:|---:|
| dev (for reference) | 14 | 0.310 | 0.321 | 0.714 | 0.857 |
| test (sealed) | 14 | 0.324 | 0.351 | 0.571 | 0.929 |

* No tuning followed the opening; the opening is logged in `eval/test_openings.log`.
* F1 on test is close to dev, so the agent does not look over-fitted to the dev set.
* Risk-class accuracy is lower on test (0.571 against 0.714). With 14 incidents that gap is within noise, but risk
  classification stays the weakest metric.

## Orchestrator and swarm
A sequential re-run (`INCIDENT_SEQUENTIAL=1`) still met the provider rate limit: the orchestrator produced 5 valid
dev incidents of 14 (F1 0.245, not comparable) and none on the lab; the swarm was not re-run. Whether multi-agent
designs beat one agent is still unknown.

## Added since v1.0.0
* Test coverage 97.3% (2,583 tests), shown on every CI run with a 95% floor.
* Container images apply Debian security updates at build time (Trivy was failing on OpenSSL).
* Offline demo, an approval-flow demo on a real service (restart-safe, applied once), a dashboard screenshot and demo
  GIFs generated from real output.
* The measurement report separates degraded runs from scores and `--resume` retries rate-limited ones.
""",
    encoding="utf-8",
)
if fails:
    print("\n".join(fails), file=sys.stderr)
    sys.exit(1)
print("stage22l docs updated")
