# v1.0.0 release notes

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
