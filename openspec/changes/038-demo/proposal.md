# 038 - One-command demo (Stage 22, step 3)

## Why
A visitor should see the system work in under a minute, without a key, and without being misled about quality.

## What
`scripts/demo.py` (plus `demo.ps1`, `demo.sh`): a safe incident handled end to end, a risky fix refused in shadow mode
(dry run), assist mode parked for a human, and the 33-attack security suite summary. Offline it uses the scripted
model and says so; `--live` uses the real model from the local `.env`.

## Not in scope
Recorded video/GIF (the demo is meant to be recorded by the owner), approval through the HTTP service (covered by
`acceptance`), new measurements.

## Tests
`tests/test_demo.py` runs the offline demo and checks the honesty banner and the key outcomes.
