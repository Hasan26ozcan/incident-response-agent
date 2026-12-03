# Release measurement plan (Stage 22, step 4)

Goal: replace the single real-model row in `docs/MEASUREMENTS.md` (Groq `gpt-oss-120b`, lab, n=5) with a table that is
wide enough to be honest, using **free providers only**. Nothing here is estimated: every number comes from
`python -m incident_agent.measure report`.

Rules that stay in force: keys live only in the local `.env`; never paste a key anywhere; the test split is not opened here.

## Order (cheapest and most informative first)

Run in PowerShell from the repo root, venv active. Each command is resumable: if the provider answers 429 or the daily
quota ends, stop, wait, and re-run the same line with `--resume`.

```powershell
# 0. Is the key alive?
python scripts\check_provider.py groq/openai/gpt-oss-120b

# 1. Same agent, bigger sample: the dev set (14) plus the real lab captures (5)
python -m incident_agent.measure run agents --only react-120b --sets dev,lab --pace 20 --resume

# 2. Does a multi-agent design beat a single agent? (about 2x and 2.3x the calls of step 1)
python -m incident_agent.measure run agents --only orchestrator-120b --sets dev,lab --pace 20 --resume
python -m incident_agent.measure run agents --only swarm-120b --sets dev,lab --pace 20 --resume

# 3. Model size and cost: the cascade (cheap model first, strong model on escalation)
python -m incident_agent.measure run cascade --only react-20b --sets dev,lab --pace 20 --resume
python -m incident_agent.measure run cascade --only react-cascade --sets dev,lab --pace 20 --resume

# 4. Optional, needs MISTRAL_API_KEY in .env
python -m incident_agent.measure run models --only react-mistral-large --sets dev,lab --pace 20 --resume

# 5. Write the table
python -m incident_agent.measure report agents
python -m incident_agent.measure report cascade
```

Estimated calls (from `measure plan`): react about 114, orchestrator about 228, swarm about 266, cascade about 148 per
config over dev+lab. Free tiers have daily token limits, so expect to spread this over several days. That is fine.

## What to do with the results

* Commit `docs/MEASUREMENTS.md` and the files under `eval/measure/` as produced. Do not edit numbers by hand.
* If an agent scores worse than the single ReAct agent, **say so** in the release notes. A negative result is a result.
* With n=19 the intervals stay wide; write "indicative, not proven" next to any ranking whose interval overlaps.
* A config that hits 429 and cannot finish is reported as "not completed (provider quota)", never as a score.
* Gemma through OpenRouter stays "not measured" until the shared quota allows it.

## Not done on purpose

* The held-out **test split** stays closed until the very end, once, after everything above is frozen.
* No paid providers, no estimated costs: unpriced models are shown as unknown, never as 0.
