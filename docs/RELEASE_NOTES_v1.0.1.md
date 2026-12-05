# v1.0.1: test-split result, coverage, demos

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
dev incidents of 14 (F1 0.245, not comparable) and none on the lab; the swarm was not re-run. Whether multi-agent designs
beat one agent is still unknown.

## Added since v1.0.0
* Test coverage 97.3% (2,583 tests), shown on every CI run with a 95% floor.
* Container images apply Debian security updates at build time (Trivy was failing on OpenSSL).
* Offline demo, an approval-flow demo on a real service (restart-safe, applied once), a dashboard screenshot and demo GIFs
  generated from real output.
* Live-model demo GIF at `docs/demo-live.gif`; the model's diagnosis and risk classification vary by run, and remediation
  actions remain simulated.
* The measurement report separates degraded runs from scores and `--resume` retries rate-limited ones.
