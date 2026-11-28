# 036 - OpenRouter provider and campaign

Why: the user listed free OpenRouter models (Gemma 4 26B A4B / 31B with native function calling). Which one is best is a
measurement, not an opinion, so the measurement tooling must be able to run them.

What: `openrouter` provider (OpenAI-compatible, key `OPENROUTER_API_KEY` from the environment only, paced at 3.5 s),
`openrouter` campaign (gemma-26b, gemma-31b, gpt-oss-120b, cascade gemma-26b>gemma-31b), `scripts/check_provider.py`.

Not changed: price table (free models stay "unpriced = unknown", never 0), test split stays closed, no key ever printed.
