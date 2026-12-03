# 039 - Release preparation (Stage 22, step 4)

Adds the measurement plan (`docs/RELEASE_MEASUREMENT_PLAN.md`), draft release notes with the known limits stated up
front, and `scripts/release_check.py`, a read-only gate that refuses to pass while notes are a draft, diagrams are
missing, fewer than four real-model rows exist, the tree is dirty, `.env` is tracked or the tag already exists.

Not in scope: running the measurements (needs the owner's local `.env`), opening the held-out test split.
