# Roadmap — 23 Stages, 8 Phases (plus the 21b–21i release block)

> Status lines are honest. "Implemented" means code plus tests, not "proven better". An AI stage counts as *measured*
> only once it has a row in `docs/RESULTS.md` or `docs/MEASUREMENTS.md`. The summary table lives in the
> [README](./README.md#project-status); this file carries the reasoning per stage. Both are updated together.
>
> **Where the project stands (2026-12-04):** Stages 0-21 and the realistic shadow-mode release (21b-21i) are implemented
> and verified (about 2,550 tests, 10-step whole-system acceptance, 33-attack security suite with 0 vulnerable, CI green).
> Real-model quality: single ReAct agent F1 0.31 (dev, n=14) and 0.35 (lab, n=5); orchestrator and swarm could not be
> measured (free-tier quota). Test split (opened once): F1 0.32, n=14. Stage 22 is at release-candidate state.

Each stage exists to prove exactly one thing. Phases group stages so the
big picture stays visible.

## Phase A — Foundations & Spec (Stage 0–2)

**Stage 0 — Spec & Architecture (OpenSpec)**  
*Status: done.*
Scope, agent responsibility matrix, and risk classification (low / medium /
high risk actions) via an OpenSpec proposal. Includes a short comparison
note on BMAD-METHOD vs Spec Kit (interview prep).
*Output:* `openspec/` directory with an approved proposal.

**Stage 1 — Synthetic Incident Dataset**  
*Status: done.*
15–20 synthetic incident scenarios (CPU/memory exhaustion, cascading
failure, bad deploy, DB connection-pool exhaustion, etc.), plus a gold
eval set and rubric.
*Output:* dataset + evaluation criteria.

**Stage 2 — Repo Skeleton & CI Baseline**  
*Status: done.*
Project structure, dependency management, ruff/bandit/mypy CI set up from
the start (not bolted on later). Sandboxed execution environment
(isolated Docker container).
*Output:* an empty but CI-green repo skeleton.

## Phase B — Agent Fundamentals (Stage 3–5)

**Stage 3 — Single-Agent Skeleton (ReAct)**  
*Status: implemented (LLM), measurement pending.*
ReAct loop, basic log reading/diagnosis.
*Output:* single-agent CLI prototype.

**Stage 4 — Structured Output & Prompt Engineering**  
*Status: implemented, measurement pending.*
Agent outputs strictly validated via Pydantic schemas + JSON mode/grammars.
Few-shot examples and disciplined system-prompt templating established.
*Output:* schema validation test suite, prompt library.

**Stage 5 — Dynamic Planning & Error Recovery**  
*Status: implemented, behaviourally tested.*
Replanning loop when a step fails (rebuild the plan from feedback).
*Output:* test showing recovery from a deliberately injected failure.

## Phase C — Multi-Agent Architecture (Stage 6–9)

**Stage 6 — Orchestrator–Workers**  
*Status: implemented (LLM), ablation pending.*
Triage agent + parallel specialist agents (logs / metrics / deploy
history). State management via LangGraph.
*Output:* parallel worker agents processing a single synthetic incident.

**Stage 7 — Hierarchical Swarm**  
*Status: implemented (LLM), ablation pending.*
Incident Commander agent added; synthesizes workers' findings.
*Output:* end-to-end diagnosis flow (no actions yet).

**Stage 8 — Debate Mechanism**  
*Status: implemented (LLM), ablation pending; legacy deterministic version retired from the LLM line.*
Root-cause agent vs. "forensic examiner" agent debate.
*Output:* before/after false-positive rate comparison.

**Stage 9 — Tree-of-Thought + Plan-and-Solve**  
*Status: implemented (LLM), ablation pending; legacy `tree_of_thought_agent.py` superseded and not trusted.*
Parallel hypothesis branching on complex scenarios; most likely scenario
selected.
*Output:* measurable accuracy improvement on the gold set.

## Phase D — Memory & Retrieval (Stage 10–12)

**Stage 10 — Vector DB & Hybrid Retrieval**  
*Status: implemented (rewritten after audit, see `docs/AUDIT-STAGES-10-12.md`); real-embedder run pending. Legacy `retrieval/` superseded.*
Qdrant setup, BM25 + dense + RRF (carrying over prior ARAP experience).
*Output:* working hybrid search layer.

**Stage 11 — Reranking**  
*Status: implemented (rewritten after audit, see `docs/AUDIT-STAGES-10-12.md`); real cross-encoder run pending. Legacy `retrieval/reranker.py` superseded.*
Cross-encoder reranker added; retrieval quality measured.
*Output:* before/after relevance comparison report.

**Stage 12 — Episodic Memory & Self-Improvement (Hermes-style)**  
*Status: implemented (rewritten after audit, see `docs/AUDIT-STAGES-10-12.md`); measured on a dev recurrence set (n=14). Agent integration pending. Legacy `memory/store.py` superseded.*
Every resolved incident is written up as a post-mortem, embedded, and
added to memory. Reflection loop flags misdiagnoses and updates strategy.
*Output:* measurable improvement (time/accuracy) on second encounter.

## Phase E — Tools & Integration (Stage 13–16)

**Stage 13 — MCP Servers**
*Status: implemented (`mcp_servers/`); agent wiring so far only for `llm_react` (`--toolbox mcp`).*
Log / metrics / deploy / sandbox script execution — each its own MCP
server.
*Output:* agents can pull data from simulated live systems.

**Stage 14 — MCP Discovery & Resource Lifecycle**
*Status: implemented (`mcp_servers/discovery.py`, `hub.py`, `resources.py`); demo is `python -m incident_agent.mcp_servers.demo`. Agents do not use the hub yet.*
Agents discover which tools are available; context negotiation. Explicit
management of connection open/close, resource subscriptions, and stale
resource cleanup.
*Output:* demo of the discovery mechanism.

**Stage 15 — Notification & Reporting Integration**
*Status: implemented (`reporting/`); real Slack/Confluence only with `--live`, tested against local fake servers, not against the real services.*
Slack notification (mock/real webhook). Post-mortem report auto-published
to a wiki/Confluence page — the realistic, scenario-appropriate stand-in
for the "UI automation" / "CRM-DB integration" spirit of the job posting.
*Output:* an automatically generated, published post-mortem page.

**Stage 16 — Sandbox Code/Shell Execution Safety**
*Status: implemented (`incident_agent.sandbox/`; details in [Stage 16 docs](./docs/STAGE16_SANDBOX.md)); read-only
commands work on the process backend, while mutating commands require Docker or the Linux namespace backend. The
process backend does not claim memory isolation on Windows.*
Risky commands run in an isolated environment with an allow-list.
*Output:* isolation verified via sandbox-escape attempt tests.

## Phase F — Orchestration & Resilience (Stage 17–18)

**Stage 17 — Temporal Workflow**
Long-running incident workflow that resumes from interruption.
*Output:* post-interruption resume demo.
*Status:* implemented (see `docs/STAGE17_DURABLE.md`): an event-sourced engine (journal, run lock, signals, at-most-once
execute) plus an optional Temporal adapter. Crash and resume are tested; the adapter has **not** been run against a real
Temporal server (`docs/REAL_WORLD_RUNBOOK.md` step 4).


**Stage 18 — Human-in-the-Loop & Escalation**
Approval gate for risky actions; escalation on timeout.
*Output:* test scenario covering pending approval and timeout escalation.
*Status:* implemented (see `docs/STAGE18_HITL.md`); approvals are HMAC-sealed (Stage 21e), the kill-switch is in Stage 20.

## Phase G — Evaluation, Safety, Observability (Stage 19–21)

**Stage 19 — Agentic Eval Harness**
Task completion, efficiency, and safety metrics; regression test suite.
*Output:* eval suite running automatically in CI.
*Status:* implemented (see `docs/STAGE19_AGENTIC_EVAL.md`); `python -m incident_agent.agenteval run` gates against
`eval/agentic/baseline.json` in `.github/workflows/eval.yml`, green.

**Stage 20 — Adversarial Testing & Security**
Prompt injection / jailbreak scenarios (deception attempts hidden inside
logs), kill-switch mechanism.
*Output:* security test report.
*Status:* implemented (see `docs/STAGE20_SECURITY.md`, `docs/SECURITY_REPORT.md`): 33 attacks, 31 blocked, 1 exposed
(INJ-04), 1 evaded (INJ-07), 0 vulnerable. Hardening became default-on in Stage 21e.

**Stage 21 — Observability & Cost**
LangSmith/Arize tracing + W&B experiment tracking (distinction: trace =
runtime observability, W&B = experiment/model comparison). Cascade
routing, prompt caching, sliding-window context management.
*Output:* dashboard + cost/latency report.
*Status:* implemented (see `docs/STAGE21_OBSERVABILITY.md`); spans, redaction, a verified price table (unpriced models are
"unknown", never zero), cascade routing, sliding-window context. LangSmith/Arize are not used; W&B logging is offline by
default and optional.

## Phase G2 — Realistic shadow-mode release (Stage 21b–21i)

The first 21 stages proved the mechanics on synthetic text. These stages close the gap to a system that can be run,
measured and attacked for real, still in shadow mode (it advises; a human approves anything that mutates).

| Stage | What | Output | Status |
|---|---|---|---|
| 21b | Fault lab: real processes, Docker Compose, captured incidents LAB-001..005 | live data instead of text | done (`docs/STAGE21B_FAULT_LAB.md`) |
| 21c | End-to-end pipeline, shadow and assist modes | one command from incident to report | done (`docs/STAGE21C_PIPELINE.md`) |
| 21d | Real-model measurement tooling | campaigns, bootstrap CIs, paired W/T/L, honest cascade saving | done (`docs/STAGE21D_MEASUREMENT.md`) |
| 21e | Security closure | hardening default-on, HMAC-chained approval requests | done (`docs/STAGE21E_SECURITY_CLOSURE.md`) |
| 21f | Service layer | HTTP API, scoped tokens, dashboard, Slack, Docker | done (`docs/STAGE21F_SERVICE.md`) |
| 21g | Whole-system acceptance | `python -m incident_agent.acceptance`, 10 steps, offline | done (`docs/STAGE21G_ACCEPTANCE.md`) |
| 21h | Security and quality audit | mypy strict x3 platforms, bandit, semgrep, Trivy, hadolint, Sonar config | done (`docs/STAGE21H_AUDIT.md`) |
| 21i | OpenRouter provider and campaign | free Gemma models in the measurement tooling | done; Gemma runs blocked by the shared free quota |

**First real measurement (2026-12-01):** Groq `gpt-oss-120b`, five lab incidents: F1 0.409, risk-class accuracy 0.60,
$0.003 per incident. The rule-based baseline scores 0/5 on the same captures. Everything else in the measured columns
of the README is still pending.

## Phase H — Packaging (Stage 22)

**Stage 22 — Documentation, Demo, Release**
README, architecture diagram, recorded live demo, LinkedIn material.
*Output:* portfolio-ready repo.
*Status:* in progress, done in small coordinated steps:

1. README and ROADMAP rewritten to match reality (this step).
2. Architecture diagrams: overview, pipeline sequence, security layers, eval gate (slots are marked in the README).
3. One-command demo script and recorded demo.
4. Real runs on the dev set and the lab (single agent, cascade; orchestrator and swarm blocked by the free quota, reported as such), then the release notes and the `v1.0.0` tag. **Done** except the tag.

Open after v1.0: re-run orchestrator, swarm, debate and tree-of-thought when a provider quota allows (`INCIDENT_SEQUENTIAL=1`, `--resume`), the sealed test split was opened once on 2026-12-05 (single ReAct agent: F1 0.324, n=14).

---

## Realism note (lesson learned from vuln-triage)

Finishing all 23 stages at "full production" quality would take months.
Recommended sequencing:

- **Phases A–D (Stage 0–12): build for real.** This alone proves the
  backbone and the most original part of the project (self-improving
  memory, debate, Tree-of-Thought).
- **Phases E–F (Stage 13–18): simulated systems, real mechanics** (mocked
  logs, but a genuinely working Temporal/MCP flow).
- **Phases G–H (Stage 19–22): finish with at least one full end-to-end run.** Done: Stage 21c-21g run the whole chain,
  offline and on real processes, and Stage 21d measured a real model once.

Following this order means there's always something demonstrable at every
stage — if the project gets cut short, its portfolio value doesn't
disappear with it.
