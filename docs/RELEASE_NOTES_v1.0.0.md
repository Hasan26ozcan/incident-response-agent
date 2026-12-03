# v1.0.0 release notes (DRAFT until the measurements are in)

> Status: draft. The measured-results paragraph must be replaced with the output of
> `python -m incident_agent.measure report` before tagging. `python scripts/release_check.py` refuses to pass while
> this banner is present.

## What this is
An incident-response agent built evaluation-first: durable event-sourced runs, a human approval gate, a sandbox,
prompt-injection hardening, and a measurement toolchain that runs real models on free providers.

## What was verified
* Offline acceptance (10 steps) passes; about 2,550 tests; mypy strict on Linux, Windows and macOS; bandit, semgrep,
  detect-secrets, pip-audit, Trivy and hadolint in CI.
* 33-attack security suite: 31 blocked, 1 exposed (INJ-04), 1 evaded (INJ-07), 0 gap, 0 vulnerable.
* Real model on the real fault lab (5 incidents, `llm_react`, Groq `gpt-oss-120b`, 2026-12-01): F1 0.409
  [0.34, 0.48], risk-class accuracy 0.60, false-alarm accuracy 1.0, about $0.003 per incident. The rule-based baseline
  scores 0/5 on the same captures.

## Measured results
_Replace with the report output from the release measurement plan._

## Known limits (read before relying on it)
* Quality metric is a crude token-overlap F1; the sample is small. Risk-class accuracy (0.60) is the first thing to improve.
* INJ-04 (exposed) and INJ-07 (evaded) are open; see `docs/STAGE21H_AUDIT.md`.
* A process running as the same OS user as the agent could read its approval key; the HMAC chain does not cover that.
* Never run against real systems: the Temporal adapter, live Slack delivery and TLS termination have not been exercised
  against real servers.
* High-complexity functions remain (see the audit); base images are pinned by tag, not digest.
* Shadow mode (default) never executes risky commands. Assist mode needs a sealed, single-use, command-bound approval.

## Upgrade / try it
`scripts/demo.ps1` (offline, about ten seconds), then `python -m incident_agent.acceptance --quick`.
