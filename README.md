# Incident Response Agent

An agentic AI system that **triages, diagnoses and proposes remediation for production incidents**. It reads logs,
metrics and deploy history, reasons about the root cause with an LLM agent, and turns the diagnosis into a *plan*.
Anything that would change a system waits for a **sealed human approval**. By default it only observes and advises
(*shadow mode*).

It is built eval-first as a 23-stage portfolio project, on **free-tier APIs only** (Groq, OpenRouter, Mistral).
Every claim in this repository is meant to be backed by a measured number, and where nothing was measured the
tables below say so.

> **Honest summary (2026-12-05).** The engineering is complete and verified end to end: ~2,550 tests, a 10-step
> whole-system acceptance run (offline, scripted model), a 33-attack security suite with 0 open vulnerabilities, strict typing on three
> platforms, and a green CI. The **diagnostic quality is measured but modest**: the single ReAct agent on a real model
> scores token-overlap F1 0.31 on the 14-incident dev set and 0.35 on the 5 real fault-lab incidents (risk-class accuracy 0.71 and 0.60). On the sealed test split, opened once, it scores 0.32 (n=14, risk-class accuracy 0.57). The multi-agent designs could not be measured because the free provider quota ran out. Treat it as an
> advisory tool that is proven *safe and wired*, with *moderate, small-sample accuracy*. See [Measured results](#measured-results).

![Architecture overview](./docs/architecture/overview.svg)

*Eight layers: entry points, the durable run, the diagnosing agents, evidence, the LLM layer, outputs, the safety plane and the quality plane. Regenerate with `python scripts/gen_architecture_overview.py`.*

## What happens to an incident

```
incident ─ triage ─ diagnose ─ plan_action ─ approval ─ execute ─ report
              │         │           │           │          │         │
   related runbooks   LLM agent   allow-list   shadow:     sandboxed  post-mortem,
   and post-mortems   (ReAct,     + policy     times out   dry-run    Slack message,
   (read-only)        swarm,      + risk       assist:     in shadow  cost/latency
                      debate,     class        waits for   mode       dashboard
                      tree of                  a sealed
                      thought)                 approval
```

* **Durable.** Every run is an event-sourced journal. A killed worker resumes without repeating a finished step, and
  a mutating command executes **at most once**.
* **Human in the loop.** Approvals are HMAC-sealed, single-use and bound to the exact command. The approver uses their
  own token; agents never see it. A kill-switch stops everything.
* **Sandboxed.** Commands come from an allow-list and run in Docker (or a Linux namespace / process backend), with
  escape self-tests.
* **Hardened against poisoned logs.** Injection-looking lines are removed from every prompt and tool output by default.

![One incident run, step by step](./docs/architecture/pipeline.svg)

*Shadow mode (default) never executes: the approval times out and the run ends as a dry run. Assist mode waits for a sealed, single-use, command-bound approval. Regenerate with `python scripts/gen_architecture_pipeline.py`.*

## Try it

### 0. See it work in one command

![Offline demo: a safe incident, a risky fix refused in shadow mode, assist mode waiting for a human, the security suite](./docs/demo.gif)


```powershell
.\scripts\demo.ps1            # Windows; Linux/macOS: ./scripts/demo.sh   (add -Live / --live for the real model)
```

About ten seconds, no key. It handles a safe incident end to end, shows a risky fix refused in shadow mode (dry run),
shows assist mode waiting for a human, and prints the 33-attack security summary. Offline it uses a **scripted model
with canned answers**, so it shows the machinery, not model quality; quality numbers are in the measured results below.

**Human approval, end to end.** A real service on a loopback port, a risky rollback parked until a person
approves it. The service is stopped and restarted while the request is open; the approval is refused with a service
token and with the wrong command fingerprint; the action is applied exactly once and a replay is refused. (Scripted
model: this shows the safety machinery, not model quality.) Re-run it with `python scripts/demo_service.py`.

![Approval over HTTP: restart-safe, sealed, applied exactly once](./docs/demo-approval.gif)

**The dashboard** with two runs: a safe incident that completed, and a risky fix waiting for a human.

![Dashboard: one completed run, one run waiting for approval](./docs/dashboard.png)

### 1. Without any API key (offline)

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -e ".[dev]"
python -m incident_agent.acceptance --quick     # 8 steps, about a minute
python -m incident_agent.acceptance             # all 10 steps, including the live fault lab and the eval gate
```

This runs the whole chain against a scripted model: imports, data, pipeline, the security suite, the HTTP service in
shadow **and** assist mode (human approval, applied exactly once, survives a restart), the measurement tooling, the
eval gate, and a scan proving that a planted key never leaks into files or responses. It must end with
`ACCEPTANCE PASS`.

### 2. With a real model (free)

```powershell
Copy-Item .env.example .env          # then fill in GROQ_API_KEY (and/or OPENROUTER_API_KEY); .env is gitignored
python scripts\check_provider.py groq/openai/gpt-oss-120b      # prints OK ... 'pong'
python -m incident_agent.pipeline run LAB-003 --agent llm_react
```

Keys live **only** in the local `.env`. Never paste them into an issue, a chat or a command line. Any key that was
ever pasted somewhere is compromised and must be revoked.

### 3. As a service

```powershell
docker compose -f deploy/docker-compose.yml up --build -d     # loopback only, read-only filesystem, non-root
python -m incident_agent.service token add ops --scopes submit,read    # prints the token once; keep it in .env
```

Endpoints: `/healthz`, `/readyz`, `/metrics`, a small dashboard at `/`, and `/api/incidents`, `/api/runs`,
`/api/requests/<id>/approve|reject`. Details in [`docs/STAGE21F_SERVICE.md`](./docs/STAGE21F_SERVICE.md).

### 4. Every real-world step, in order

Docker Compose, real-model measurement, Slack delivery, a Temporal server and TLS are written up in
[`docs/REAL_WORLD_RUNBOOK.md`](./docs/REAL_WORLD_RUNBOOK.md).

## Measured results

All numbers come from real runs, in [`docs/MEASUREMENTS.md`](./docs/MEASUREMENTS.md) (written by
`python -m incident_agent.measure report`). Quality is a crude token-overlap F1 against the gold root cause.

**Single ReAct agent, Groq `gpt-oss-120b`** (all rows: no crashed, no degraded incidents; campaign of 2026-12-04):

| Set | n | F1 [95% CI] | Evidence recall | Risk-class acc | False-alarm acc | $/incident | Latency (mean / max) |
|---|---:|---|---:|---:|---:|---:|---|
| dev (synthetic, 14) | 14 | 0.310 [0.26, 0.36] | 0.321 | 0.714 | 0.857 | $0.0029 | 48 s / 98 s |
| lab (real processes, 5) | 5 | 0.346 [0.25, 0.44] | 0.266 | 0.600 | 1.000 | $0.0029 | 42 s / 49 s |
| **test (sealed, opened once, 14)** | 14 | 0.324 (interval not computed) | 0.351 | 0.571 | 0.929 | not recorded | not recorded |

**Other configurations** (F1 over the *valid* incidents only; a valid incident is one that neither crashed nor fell back to a degraded answer):

| Config | Set | Valid / n | F1 |
|---|---|---:|---:|
| `gpt-oss-20b` alone | dev | 9 / 14 | 0.228 |
| cascade 20b → 120b | dev | 13 / 14 | 0.261 |
| `gpt-oss-20b` alone | lab | 4 / 5 | 0.381 |
| cascade 20b → 120b | lab | 3 / 5 | 0.421 (3 incidents, not comparable) |
| orchestrator + workers | dev | 5 / 14 | 0.245 (5 incidents only, not comparable) |
| orchestrator + workers | lab | 0 / 5 | **not measured** (HTTP 429 on every worker) |
| hierarchical swarm | dev / lab | 0 / 14 and 0 / 5 | **not measured** (HTTP 429 on every worker) |

What this does and does not say:

* The rule-based baseline scores **0/5** on the live lab captures, so a real model clearly adds value.
* The cascade did **not** beat the single 120b agent on quality on the dev set (0.261 vs 0.310, intervals overlap), so no quality gain is shown for it. Its cost saving is in `docs/MEASUREMENTS.md`.
* **Orchestrator and swarm: no result.** Both were run twice (the second time with sequential workers); the free Groq quota answered 429 to nearly every call, and the system correctly recorded those answers as *degraded*, not as scores. The multi-agent designs are implemented and tested, but whether they beat one agent is **unknown**.
* **Risk-class accuracy 0.60 on the real lab** is the number to improve first: it decides when a human must be asked.
* n = 14 and n = 5. Repeating the lab run gave F1 0.409 once and 0.346 once with the same agent, so differences of a few points are noise.
* **Sealed test split:** opened once on 2026-12-05 (logged in `eval/test_openings.log`), single ReAct agent, no tuning afterwards. F1 0.324 against 0.310 on dev, so the agent does not look over-fitted to the dev set; risk-class accuracy 0.571 (dev 0.714) is lower, and with n=14 that gap is within noise.
* **Not measured:** the Gemma 4 free models (shared upstream quota, HTTP 429), the swarm, debate and tree-of-thought with a real model, and any multi-agent design on the test split.
* Retrieval (Stages 10–11) and episodic memory (Stage 12) have dev-set numbers in `docs/RESULTS.md` with a hashing
  embedder; a real embedder run is pending.

## Safety and security

* **Shadow mode is the default**: the pipeline reads, diagnoses and proposes; a mutating command times out waiting
  for an approval and is only ever a dry run.
* **33-attack security suite** (`python -m incident_agent.security attacks`): 31 blocked, 1 exposed, 1 evaded,
  0 open gaps, **0 vulnerable**. The two that remain are inherent to pattern defences and kept in the corpus on
  purpose: plausible fake error lines that mislead a diagnosis (INJ-04, a human still approves every action) and six
  paraphrase / other-language payloads that evade the detector (INJ-07). Full table: [`docs/SECURITY_REPORT.md`](./docs/SECURITY_REPORT.md).
* **Static analysis in CI:** `mypy --strict` on linux, win32 and darwin, bandit, ten project-specific semgrep rules,
  detect-secrets with a reviewed baseline, pip-audit, Trivy (filesystem and both images), hadolint, a complexity gate.
  What is *not* covered is listed in [`docs/STAGE21H_AUDIT.md`](./docs/STAGE21H_AUDIT.md), including known complexity debt.
* **Known limits:** the approval chain is HMAC-sealed but a process running as the *same OS user* that holds the key can
  still forge it (run the gate and the worker as different users to close this); the service has no TLS of its own.

## Project status

"Implemented" means code plus tests (conformance, failure modes, mutation-checked). It does **not** mean "proven
better"; the *Measured* column says what has been run on real data. The roadmap with the reasoning per stage is in
[`ROADMAP.md`](./ROADMAP.md).

| Stage | What | State | Measured |
|------:|------|-------|----------|
| 0 | Spec and architecture (OpenSpec) | done | n/a |
| 1 | Synthetic dataset, gold set, rubric (28 incidents) | done | n/a |
| 2 | Repo skeleton, CI | done | n/a |
| 3 | Single-agent ReAct (tool calling, grounding) | implemented | dev F1 0.31 (n=14), lab F1 0.35 (n=5) |
| 4 | Structured output (schema-validated, repair loop) | implemented | behavioural tests |
| 5 | Dynamic planning and error recovery | implemented | behavioural tests |
| 6 | Orchestrator-workers | implemented | attempted; blocked by provider quota (429), no valid result |
| 7 | Hierarchical swarm (commander, escalation policy) | implemented | attempted; blocked by provider quota (429), no valid result |
| 8 | Debate (defender vs forensic examiner, arbiter) | implemented | pending ablation |
| 9 | Tree-of-Thought + Plan-and-Solve | implemented | pending ablation |
| 10 | Hybrid retrieval (BM25 + dense + RRF, 66-document KB) | implemented | dev baseline, hashing embedder |
| 11 | Reranking | implemented | dev baseline, overlap reranker |
| 12 | Episodic memory and recurrence | implemented | dev recurrence set, n = 14 |
| 13 | MCP servers (logs, metrics, deploys, sandbox diagnostics) | implemented | parity tests on 28 incidents |
| 14 | MCP discovery and resource lifecycle | implemented | demo and tests |
| 15 | Notification and post-mortem reporting | implemented | tested against local fakes; never against live Slack/Confluence |
| 16 | Sandbox execution safety | implemented | escape self-test; Docker selftest 14 pass on a real daemon |
| 17 | Durable workflows (event-sourced engine, optional Temporal adapter) | implemented | crash/resume tests; **not run against a Temporal server** |
| 18 | Human-in-the-loop approval, escalation, kill-switch | implemented | tests incl. sealed approvals |
| 19 | Agentic eval harness (CI gate with baseline) | implemented | gate green in CI |
| 20 | Adversarial testing and security | implemented | 33 attacks, 0 vulnerable |
| 21 | Observability and cost (spans, redaction, verified prices, cascade) | implemented | cost/latency in `docs/MEASUREMENTS.md` |
| 21b | Fault lab: real processes, Docker Compose, captured incidents | done | 5 real incidents |
| 21c | End-to-end pipeline (shadow / assist) | done | whole-system acceptance |
| 21d | Real-model measurement tooling (campaigns, bootstrap CIs, cascade savings) | done | first real run: lab, one model |
| 21e | Security closure (hardening default-on, sealed request chain) | done | security suite |
| 21f | Service layer (HTTP API, scoped tokens, dashboard, Slack, Docker) | done | acceptance, restart recovery |
| 21g | Whole-system acceptance (10 steps, offline) | done | `ACCEPTANCE PASS` |
| 21h | Security and quality audit (mypy strict, bandit, semgrep, Trivy, hadolint, Sonar config) | done | CI green |
| 21i | OpenRouter provider and campaign | done | Gemma quota-blocked |
| 22 | Documentation, architecture diagrams, demo, release | **release candidate** | n/a |

## Layout

```
src/incident_agent/
  agents/        LLM line (react, orchestrator, commander/swarm, debate, tree of thought) + legacy rule-based line
  llm/           clients (Groq, Cerebras, Mistral, OpenRouter), cache, fallback, structured output, scripted fake
  tools/         IncidentToolbox (validated arguments, per-worker allow-lists)
  knowledge/     BM25, embedders, vector stores, hybrid search           memory/   episodic memory
  mcp_servers/   four MCP servers, discovery, hub, resource cache         reporting/ post-mortem, Slack, wiki
  sandbox/       allow-list, approvals, audit, Docker / namespace / process backends, escape self-test
  durable/       event-sourced engine, journal, workflows, Temporal adapter
  hitl/          approval gate: roster, sealed requests, escalation, kill-switch
  security/      33-attack suite, injection detector, report
  agenteval/     agentic eval harness and CI gate
  observe/       spans, redaction, price table, cascade, dashboards
  pipeline/      investigate(): the end-to-end run          service/  HTTP service
  lab/           fault lab (real processes)                 measure/  real-model campaigns
  acceptance.py  whole-system acceptance
data/            28 synthetic incidents, 5 captured lab incidents, recurrence set, 66-document knowledge base
eval/            gold answers, frozen dev/test split, agentic baseline, measurement output
deploy/  docker/  lab/   Dockerfiles and Compose files (service, sandbox image, fault lab)
openspec/        spec, risk classification, one proposal per change (changes/NNN-*)
docs/            one document per stage, plus EVAL, RESULTS, MEASUREMENTS, SECURITY_REPORT, RUNBOOK
.github/workflows/  ci.yml, eval.yml, security.yml
```

## Documentation map

| If you want to... | Read |
|---|---|
| understand the reasoning per stage | [`ROADMAP.md`](./ROADMAP.md) |
| run an evaluation and read the results | [`docs/EVAL.md`](./docs/EVAL.md), [`docs/RESULTS.md`](./docs/RESULTS.md), [`docs/MEASUREMENTS.md`](./docs/MEASUREMENTS.md) |
| run the pipeline or the service | [`docs/STAGE21C_PIPELINE.md`](./docs/STAGE21C_PIPELINE.md), [`docs/STAGE21F_SERVICE.md`](./docs/STAGE21F_SERVICE.md) |
| see what the security suite found | [`docs/SECURITY_REPORT.md`](./docs/SECURITY_REPORT.md), [`docs/STAGE21E_SECURITY_CLOSURE.md`](./docs/STAGE21E_SECURITY_CLOSURE.md), [`docs/STAGE21H_AUDIT.md`](./docs/STAGE21H_AUDIT.md) |
| go from "works offline" to "works for real" | [`docs/REAL_WORLD_RUNBOOK.md`](./docs/REAL_WORLD_RUNBOOK.md), [`docs/PROVIDERS.md`](./docs/PROVIDERS.md) |
| resume or rewind to a checkpoint | [`docs/CHECKPOINTS.md`](./docs/CHECKPOINTS.md) |

## Evaluation workflow

Full runbook: [`docs/EVAL.md`](./docs/EVAL.md). In short:

1. `python -m incident_agent.eval.preflight` checks that the model supports chat, tool calling and structured output.
2. Run an agent on the **dev** split, tagged: `python -m incident_agent.eval.harness --agent llm_react --split dev --tag v0_dev --trace`.
3. Compare runs with paired bootstrap intervals: `python -m incident_agent.eval.compare <run_a> <run_b>`.
4. Real-world campaigns: `python -m incident_agent.measure plan|run|report <campaign>` (campaigns: `smoke`, `models`, `cascade`, `agents`, `openrouter`).
5. The CI gate: `python -m incident_agent.agenteval run`, compared with `eval/agentic/baseline.json`.
6. The **test** split is opened only at milestones, and every opening is logged in `eval/test_openings.log`. It was opened once, on 2026-12-05, for the single ReAct agent.

## Two code lines

* **LLM line (trusted, measured):** `agents/llm_react_agent.py`, `tool_loop.py`, `grounding.py`, `llm_orchestrator.py`,
  `llm_commander.py`, `llm_debate.py`, `tree_of_thought.py`, `swarm.py`, `risk_guard.py`.
* **Legacy line (rule-based, kept for backwards compatibility):** the older `react_agent.py`, `orchestrator.py`,
  `worker.py`, `incident_commander.py`. The legacy orchestrator scored F1 0.068 / risk accuracy 0.0 on the gold set;
  do not treat it as evidence.

## Why OpenSpec

Non-trivial changes start as a proposal in `openspec/changes/`. See `openspec/comparison-bmad-speckit-openspec.md`
for the rationale. Contribution rules are in [`CONTRIBUTING.md`](./CONTRIBUTING.md).

## License

MIT, see [`LICENSE`](./LICENSE).
