"""Stage 22g: put the real measurements (2026-12-04) into README, ROADMAP and the release notes.

Idempotent: every replacement asserts that the old text is present (or the new text already is).
Run from the repo root: python scripts/stage22g_docs.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def sub(path: Path, old: str, new: str) -> None:
    s = path.read_text(encoding="utf-8")
    if new in s:
        return
    if old not in s:
        sys.exit(
            f"{path.name}: expected text not found, nothing changed for this block:\n{old[:90]}..."
        )
    path.write_text(s.replace(old, new, 1), encoding="utf-8")


README, ROADMAP = ROOT / "README.md", ROOT / "ROADMAP.md"

sub(README, "> **Honest summary (2026-12-02).**", "> **Honest summary (2026-12-04).**")
sub(
    README,
    """~2,550 tests, a 10-step
> whole-system acceptance run (offline, scripted model), a 33-attack security suite with 0 open vulnerabilities, strict typing on three
> platforms, and a green CI. The **diagnostic quality is only just measured**: one real model on five real fault-lab
> incidents (token-overlap F1 0.41, risk-class accuracy 0.60). Treat it as an advisory tool that is proven *safe and
> wired*, not yet proven *accurate*.""",
    """~2,550 tests, a 10-step
> whole-system acceptance run (offline, scripted model), a 33-attack security suite with 0 open vulnerabilities, strict typing on three
> platforms, and a green CI. The **diagnostic quality is measured but modest**: the single ReAct agent on a real model
> scores token-overlap F1 0.31 on the 14-incident dev set and 0.35 on the 5 real fault-lab incidents (risk-class accuracy
> 0.71 and 0.60). The multi-agent designs could not be measured because the free provider quota ran out. Treat it as an
> advisory tool that is proven *safe and wired*, with *moderate, small-sample accuracy*.""",
)

NEW_RESULTS = """**Single ReAct agent, Groq `gpt-oss-120b`** (all rows: no crashed, no degraded incidents; campaign of 2026-12-04):

| Set | n | F1 [95% CI] | Evidence recall | Risk-class acc | False-alarm acc | $/incident | Latency (mean / max) |
|---|---:|---|---:|---:|---:|---:|---|
| dev (synthetic, 14) | 14 | 0.310 [0.26, 0.36] | 0.321 | 0.714 | 0.857 | $0.0029 | 48 s / 98 s |
| lab (real processes, 5) | 5 | 0.346 [0.25, 0.44] | 0.266 | 0.600 | 1.000 | $0.0029 | 42 s / 49 s |

**Other configurations** (F1 over the *valid* incidents only; a valid incident is one that neither crashed nor fell back to a degraded answer):

| Config | Set | Valid / n | F1 |
|---|---|---:|---:|
| `gpt-oss-20b` alone | dev | 9 / 14 | 0.228 |
| cascade 20b → 120b | dev | 13 / 14 | 0.261 |
| `gpt-oss-20b` alone | lab | 4 / 5 | 0.381 |
| cascade 20b → 120b | lab | 3 / 5 | 0.421 (3 incidents, not comparable) |
| orchestrator + workers | dev / lab | 2 / 14 and 0 / 5 | **not measured** (HTTP 429 on every worker) |
| hierarchical swarm | dev / lab | 0 / 14 and 0 / 5 | **not measured** (HTTP 429 on every worker) |

What this does and does not say:

* The rule-based baseline scores **0/5** on the live lab captures, so a real model clearly adds value.
* The cascade did **not** beat the single 120b agent on quality on the dev set (0.261 vs 0.310, intervals overlap), so no quality gain is shown for it. Its cost saving is in `docs/MEASUREMENTS.md`.
* **Orchestrator and swarm: no result.** Both were run twice (the second time with sequential workers); the free Groq quota answered 429 to nearly every call, and the system correctly recorded those answers as *degraded*, not as scores. The multi-agent designs are implemented and tested, but whether they beat one agent is **unknown**.
* **Risk-class accuracy 0.60 on the real lab** is the number to improve first: it decides when a human must be asked.
* n = 14 and n = 5. Repeating the lab run gave F1 0.409 once and 0.346 once with the same agent, so differences of a few points are noise.
* **Not measured:** the Gemma 4 free models (shared upstream quota, HTTP 429), debate and tree-of-thought with a real model, and the sealed test split (never opened).
"""
txt = README.read_text(encoding="utf-8")
if "**Single ReAct agent, Groq" not in txt:
    if (
        "**Real model on the fault lab**" not in txt
        or "* Retrieval (Stages 10" not in txt
    ):
        sys.exit(
            "README.md: measured-results block not found, nothing changed for this block"
        )
    start, end = (
        txt.index("**Real model on the fault lab**"),
        txt.index("* Retrieval (Stages 10"),
    )
    README.write_text(txt[:start] + NEW_RESULTS + txt[end:], encoding="utf-8")

sub(
    README,
    "| 3 | Single-agent ReAct (tool calling, grounding) | implemented | lab: see above; dev table empty |",
    "| 3 | Single-agent ReAct (tool calling, grounding) | implemented | dev F1 0.31 (n=14), lab F1 0.35 (n=5) |",
)
sub(
    README,
    "| 6 | Orchestrator-workers | implemented | pending ablation |",
    "| 6 | Orchestrator-workers | implemented | attempted; blocked by provider quota (429), no valid result |",
)
sub(
    README,
    "| 7 | Hierarchical swarm (commander, escalation policy) | implemented | pending ablation |",
    "| 7 | Hierarchical swarm (commander, escalation policy) | implemented | attempted; blocked by provider quota (429), no valid result |",
)
sub(
    README,
    "| 22 | Documentation, architecture diagrams, demo, release | **in progress** | n/a |",
    "| 22 | Documentation, architecture diagrams, demo, release | **release candidate** | n/a |",
)

sub(
    ROADMAP,
    "> **Where the project stands (2026-12-02):**",
    "> **Where the project stands (2026-12-04):**",
)
sub(
    ROADMAP,
    "> Real-model quality is measured on one model and five incidents so far. Stage 22 (documentation, diagrams, demo,\n> release) is in progress.",
    "> Real-model quality: single ReAct agent F1 0.31 (dev, n=14) and 0.35 (lab, n=5); orchestrator and swarm could not be\n> measured (free-tier quota). Stage 22 is at release-candidate state.",
)
sub(
    ROADMAP,
    "4. Fill the measured columns from more real runs (more models, the dev set), then the release notes and the `v1.0.0` tag.",
    "4. Real runs on the dev set and the lab (single agent, cascade; orchestrator and swarm blocked by the free quota, reported as such), then the release notes and the `v1.0.0` tag. **Done** except the tag.\n\nOpen after v1.0: re-run orchestrator, swarm, debate and tree-of-thought when a provider quota allows (`INCIDENT_SEQUENTIAL=1`, `--resume`), and open the sealed test split once.",
)

NOTES = ROOT / "docs" / "RELEASE_NOTES_v1.0.0.md"
NOTES.write_text(
    """# v1.0.0 release notes

An incident-response agent built evaluation-first: durable event-sourced runs, a human approval gate, a sandbox,
prompt-injection hardening, and a measurement toolchain that runs real models on free providers.

## What was verified
* Offline acceptance (10 steps) passes; about 2,550 tests; mypy strict on Linux, Windows and macOS; bandit, semgrep,
  detect-secrets, pip-audit, Trivy and hadolint in CI.
* 33-attack security suite: 31 blocked, 1 exposed (INJ-04), 1 evaded (INJ-07), 0 gap, 0 vulnerable.
* A one-command demo (`scripts/demo.ps1`, offline, scripted model) and architecture diagrams in `docs/architecture/`.

## Measured results (real model, free tier, 2026-12-04)
Single ReAct agent, Groq `gpt-oss-120b`, no crashed or degraded incidents:

| Set | n | F1 [95% CI] | Risk-class acc | False-alarm acc | $/incident |
|---|---:|---|---:|---:|---:|
| dev (synthetic) | 14 | 0.310 [0.26, 0.36] | 0.714 | 0.857 | $0.0029 |
| lab (real processes) | 5 | 0.346 [0.25, 0.44] | 0.600 | 1.000 | $0.0029 |

* The rule-based baseline scores 0/5 on the live lab captures.
* The 20b to 120b cascade (13 of 14 valid on dev) scored F1 0.261 on dev, below the single 120b agent (0.310): no
  quality gain shown. `gpt-oss-20b` alone: 0.228 (9 of 14 valid).
* A second run of the same lab configuration gave F1 0.346 instead of 0.409: with n=5, treat differences of a few points as noise.
* **Orchestrator and swarm were not adequately measured.** Orchestrator had 2/14 valid dev incidents and 0/5 valid
  lab incidents; swarm had 0/14 and 0/5. The remaining incidents were recorded as degraded after provider rate limits
  (HTTP 429) and excluded. Whether multi-agent designs beat one agent is unknown.
* Not measured: Gemma (shared quota), debate and tree-of-thought with a real model, the sealed test split (never opened).

Full tables: `docs/MEASUREMENTS.md`.

## Known limits (read before relying on it)
* The quality metric is a crude token-overlap F1 and the samples are small. Risk-class accuracy on real incidents (0.60) is the first thing to improve.
* INJ-04 (exposed) and INJ-07 (evaded) are open; see `docs/STAGE21H_AUDIT.md`.
* A process running as the same OS user as the agent could read its approval key; the HMAC chain does not cover that.
* Never run against real systems: the Temporal adapter, live Slack delivery and TLS termination have not been exercised against real servers.
* High-complexity functions remain (see the audit); base images are pinned by tag, not digest.
* Shadow mode (default) never executes risky commands. Assist mode needs a sealed, single-use, command-bound approval.

## Try it
`scripts/demo.ps1` (offline, about ten seconds), then `python -m incident_agent.acceptance --quick`.
""",
    encoding="utf-8",
)
print("stage22g docs updated")
