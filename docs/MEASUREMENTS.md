# Measured results (real providers)

Quality = token-overlap F1 against gold root cause (a crude metric; see docs). 95% intervals are bootstrap over incidents.

## lab set (reference: react-120b)

| config | model | n | crashed | F1 [95% CI] | evid. recall | risk acc | false-alarm acc | $/incident | latency s (mean/max) | vs ref (F1 diff, W/T/L) |
|---|---|---|---|---|---|---|---|---|---|---|
| react-120b | groq/openai/gpt-oss-120b | 5 | 0 | 0.409 [0.34,0.48] | 0.333 | 0.600 | 1.000 | 0.00308 | 73.52/94.97 | - |

> Sample size 5: differences of a few points are within noise. Treat rankings as indicative, not proven.

Costs use the verified price table; models without a verified price are counted as 'unpriced', never as free.
