# 041 - Test coverage visible and guarded (Stage 22h)

Coverage rises from 96.5% to 97.3% (368 statements untested): new tests for service edge cases, CLI entry points, prompt
formatters, schemas, the MCP demo and report outcomes. CI now prints a coverage summary on every run page, uploads the HTML
report and fails below 95%. `durable/temporal.py` (9%) stays low on purpose: it needs a Temporal server that has never been
available here, and the docs already say so.
